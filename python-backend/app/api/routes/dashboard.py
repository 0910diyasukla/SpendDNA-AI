from fastapi import APIRouter, Depends

from app.analytics.aggregates import build_dashboard_payload
from app.api.deps import verify_internal_secret
from app.db import repository

router = APIRouter()


@router.get("/dashboard", dependencies=[Depends(verify_internal_secret)])
async def dashboard() -> dict:
    transactions = await repository.list_user_transactions()
    payload = build_dashboard_payload(transactions)
    return {"ok": True, **payload}
