from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import verify_internal_secret

router = APIRouter()


class ProcessStatementJob(BaseModel):
    statement_id: str
    user_id: str
    s3_bucket: str
    s3_key: str


@router.post("/jobs/process-statement", dependencies=[Depends(verify_internal_secret)])
async def process_statement(job: ProcessStatementJob) -> dict:
    """
    Phase 2–3 entrypoint for SQS/local queue workers.

    Flow to implement:
      download S3 → parse → mask → categorize → embed → write RDS → invalidate Redis
    """
    return {
        "accepted": True,
        "statement_id": job.statement_id,
        "status": "queued",
        "note": "Worker pipeline wiring lands in Phase 2. Job contract is frozen.",
        "payload": job.model_dump(),
    }


class EnqueueRequest(BaseModel):
    statement_id: str = Field(..., min_length=1)
    user_id: str = Field(..., min_length=1)
    s3_bucket: str
    s3_key: str


@router.post("/jobs/enqueue", dependencies=[Depends(verify_internal_secret)])
async def enqueue(body: EnqueueRequest) -> dict:
    # Phase 2: push to Redis list (local) or AWS SQS (prod)
    return {
        "enqueued": True,
        "mode": "local-stub",
        "job": body.model_dump(),
    }
