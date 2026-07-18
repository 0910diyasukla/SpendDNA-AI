from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import verify_internal_secret
from app.db import repository
from app.insights.engine import (
    build_basic_insights,
    compute_health_score,
    enrich_insights_with_llm,
)

router = APIRouter()


class InsightsRequest(BaseModel):
    transactions: list[dict] = Field(default_factory=list)


@router.post("/insights", dependencies=[Depends(verify_internal_secret)])
async def insights(body: InsightsRequest) -> dict:
    transactions = body.transactions
    if not transactions:
        transactions = await repository.list_user_transactions()

    insight_list = build_basic_insights(transactions)
    insight_list = await enrich_insights_with_llm(insight_list, transactions)
    health = compute_health_score(transactions)

    if transactions:
        try:
            await repository.save_insights(insight_list, health)
        except Exception:
            pass

    return {"insights": insight_list, "health": health}
