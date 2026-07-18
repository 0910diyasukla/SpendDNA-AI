"""RAG chat — pgvector retrieval + Ollama Qwen with masked text only."""

from __future__ import annotations

from app.db import repository
from app.llm.ollama import chat_completion, embed_text, ollama_available
from app.masking.pii import mask_sensitive_text

SYSTEM_PROMPT = (
    "You are SpendDNA AI, a helpful financial assistant. "
    "Answer using ONLY the masked transaction context provided. "
    "Never invent account numbers, cards, or personal identifiers. "
    "If context is insufficient, say so briefly."
)


async def answer_question(
    question: str,
    retrieved_transactions: list[dict] | None = None,
) -> dict:
    safe_question = mask_sensitive_text(question)
    context = retrieved_transactions or []

    if not context:
        db_rows = await repository.list_user_transactions(limit=200)
        context = db_rows

    citations: list[str] = []
    mode = "stub"

    if await ollama_available():
        query_embedding = await embed_text(safe_question)
        if query_embedding:
            vector_hits = await repository.vector_search_transactions(query_embedding, limit=8)
            if vector_hits:
                context = vector_hits
                mode = "pgvector"

        if context:
            context_lines = []
            for txn in context[:12]:
                txn_id = txn.get("id")
                if txn_id:
                    citations.append(str(txn_id))
                context_lines.append(
                    f"- {txn.get('txn_date') or 'n/a'} | "
                    f"{txn.get('description_masked') or txn.get('description', '')} | "
                    f"₹{float(txn.get('amount', 0)):,.2f} | "
                    f"{txn.get('category') or 'Uncategorized'}"
                )

            prompt = (
                f"Question: {safe_question}\n\n"
                f"Masked transactions:\n" + "\n".join(context_lines)
            )
            llm_answer = await chat_completion(SYSTEM_PROMPT, prompt)
            if llm_answer:
                await repository.save_chat_message(
                    role="user",
                    content=safe_question,
                    retrieved_txn_ids=citations,
                )
                await repository.save_chat_message(
                    role="assistant",
                    content=llm_answer,
                    retrieved_txn_ids=citations,
                )
                return {
                    "answer": llm_answer,
                    "question": safe_question,
                    "citations": citations,
                    "mode": "ollama-rag" if mode == "pgvector" else "ollama-context",
                }

    if not context:
        return {
            "answer": (
                "Upload a bank statement first. I need masked transactions in the "
                "database before I can answer spending questions."
            ),
            "question": safe_question,
            "citations": [],
            "mode": "stub",
        }

    debits = sum(abs(float(t.get("amount", 0))) for t in context if float(t.get("amount", 0)) < 0)
    credits = sum(float(t.get("amount", 0)) for t in context if float(t.get("amount", 0)) > 0)
    top_cat = max(
        {(t.get("category") or "Miscellaneous"): 1 for t in context},
        key=lambda c: sum(
            abs(float(t.get("amount", 0)))
            for t in context
            if (t.get("category") or "Miscellaneous") == c and float(t.get("amount", 0)) < 0
        ),
        default="Miscellaneous",
    )

    return {
        "answer": (
            f"Based on {len(context)} masked transactions: total debits ₹{debits:,.0f}, "
            f"credits ₹{credits:,.0f}. Highest activity category in context: {top_cat}. "
            "Install Ollama and pull qwen2.5:7b + nomic-embed-text for natural-language answers."
        ),
        "question": safe_question,
        "citations": [str(t.get("id")) for t in context if t.get("id")],
        "mode": "context-summary",
    }
