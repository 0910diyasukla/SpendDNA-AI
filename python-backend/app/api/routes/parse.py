from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import BaseModel, Field

from app.analytics.aggregates import detect_anomalies
from app.api.deps import verify_internal_secret
from app.categorizer.pipeline import categorize_transaction
from app.config import get_settings
from app.db import repository
from app.llm.ollama import embed_text
from app.masking.pii import mask_sensitive_text
from app.parser.extract import extract_transactions_from_pdf

router = APIRouter()


class ProcessTextRequest(BaseModel):
    description: str = Field(..., min_length=1)
    amount: float = 0.0


@router.post("/parse/upload-test", dependencies=[Depends(verify_internal_secret)])
async def parse_upload_test(file: UploadFile = File(...)) -> dict:
    """Local/dev helper: parse an uploaded PDF without S3/SQS."""
    settings = get_settings()
    if file.content_type not in ("application/pdf", "application/octet-stream"):
        return {"ok": False, "error": "Only PDF files are accepted"}

    data = await file.read()
    if len(data) > settings.max_upload_bytes:
        return {"ok": False, "error": "File exceeds 20MB limit"}

    tmp = Path("uploads")
    tmp.mkdir(exist_ok=True)
    path = tmp / (file.filename or "statement.pdf")
    path.write_bytes(data)

    raw_rows = extract_transactions_from_pdf(path)
    processed = []
    for row in raw_rows:
        masked = mask_sensitive_text(row["description"])
        category = categorize_transaction(masked, row["amount"])
        processed.append(
            {
                **row,
                "description_masked": masked,
                **category,
                "txn_type": "debit" if row["amount"] < 0 else "credit",
            }
        )

    detect_anomalies(processed)

    embeddings: list[list[float] | None] = []
    for txn in processed:
        embeddings.append(await embed_text(txn["description_masked"]))

    db_saved = False
    statement_id = None
    db_error = None
    try:
        await repository.ensure_dev_user()
        saved = await repository.save_statement_transactions(
            file_name=file.filename or "statement.pdf",
            file_size=len(data),
            transactions=processed,
            embeddings=embeddings,
        )
        db_saved = True
        statement_id = saved["statement_id"]
    except Exception as exc:
        db_error = str(exc)

    return {
        "ok": True,
        "file_name": file.filename,
        "bytes": len(data),
        "transaction_count": len(processed),
        "transactions": processed[:100],
        "db_saved": db_saved,
        "statement_id": statement_id,
        "db_error": db_error,
    }


@router.post("/mask-and-categorize", dependencies=[Depends(verify_internal_secret)])
def mask_and_categorize(body: ProcessTextRequest) -> dict:
    masked = mask_sensitive_text(body.description)
    category = categorize_transaction(masked, body.amount)
    return {
        "description_raw": body.description,
        "description_masked": masked,
        **category,
    }
