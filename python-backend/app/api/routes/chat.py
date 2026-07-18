from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import verify_internal_secret
from app.chat.rag import answer_question

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    transactions: list[dict] = Field(default_factory=list)


@router.post("/chat", dependencies=[Depends(verify_internal_secret)])
async def chat(body: ChatRequest) -> dict:
    return await answer_question(body.question, body.transactions or None)
