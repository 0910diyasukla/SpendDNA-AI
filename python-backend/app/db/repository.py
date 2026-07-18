from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from typing import Any

import asyncpg

from app.db.pool import get_pool
from app.llm.ollama import DEV_USER_ID


def _vector_literal(values: list[float]) -> str:
    return "[" + ",".join(f"{v:.8f}" for v in values) + "]"


def _row_to_dict(row: asyncpg.Record) -> dict[str, Any]:
    data = dict(row)
    for key, value in data.items():
        if isinstance(value, (datetime, date)):
            data[key] = value.isoformat()
        elif hasattr(value, "__float__") and key in {"amount", "balance"}:
            data[key] = float(value)
    return data


async def ensure_dev_user() -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO users (id, cognito_sub, email, display_name)
            VALUES ($1, 'dev-bypass', 'dev@spenddna.local', 'Local Dev User')
            ON CONFLICT (id) DO NOTHING
            """,
            uuid.UUID(DEV_USER_ID),
        )


async def clear_user_financial_data() -> None:
    pool = await get_pool()
    user_id = uuid.UUID(DEV_USER_ID)
    async with pool.acquire() as conn:
        async with conn.transaction():
            await conn.execute("DELETE FROM transactions WHERE user_id = $1", user_id)
            await conn.execute("DELETE FROM statements WHERE user_id = $1", user_id)
            await conn.execute("DELETE FROM insights WHERE user_id = $1", user_id)
            await conn.execute("DELETE FROM financial_scores WHERE user_id = $1", user_id)
            await conn.execute("DELETE FROM chat_messages WHERE user_id = $1", user_id)


async def save_statement_transactions(
    *,
    file_name: str,
    file_size: int,
    transactions: list[dict[str, Any]],
    embeddings: list[list[float] | None],
) -> dict[str, Any]:
    pool = await get_pool()
    statement_id = uuid.uuid4()

    async with pool.acquire() as conn:
        async with conn.transaction():
            await conn.execute(
                "DELETE FROM transactions WHERE user_id = $1",
                uuid.UUID(DEV_USER_ID),
            )
            await conn.execute(
                "DELETE FROM statements WHERE user_id = $1",
                uuid.UUID(DEV_USER_ID),
            )
            await conn.execute(
                """
                INSERT INTO statements (
                  id, user_id, file_name, file_size_bytes, content_type,
                  s3_bucket, s3_key, status, processed_at
                )
                VALUES ($1, $2, $3, $4, 'application/pdf', 'local', $5, 'ready', NOW())
                """,
                statement_id,
                uuid.UUID(DEV_USER_ID),
                file_name,
                file_size,
                str(statement_id),
            )

            saved_ids: list[str] = []
            for txn, embedding in zip(transactions, embeddings, strict=False):
                txn_id = uuid.uuid4()
                txn_date = txn.get("date")
                parsed_date = None
                if isinstance(txn_date, str) and txn_date:
                    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y"):
                        try:
                            parsed_date = datetime.strptime(txn_date, fmt).date()
                            break
                        except ValueError:
                            continue

                await conn.execute(
                    """
                    INSERT INTO transactions (
                      id, user_id, statement_id, txn_date, description_raw,
                      description_masked, amount, balance, txn_type, category,
                      subcategory, categorization_method, is_anomaly, anomaly_reasons,
                      embedding
                    )
                    VALUES (
                      $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14,
                      $15::vector
                    )
                    """,
                    txn_id,
                    uuid.UUID(DEV_USER_ID),
                    statement_id,
                    parsed_date,
                    txn.get("description"),
                    txn.get("description_masked") or txn.get("description") or "",
                    float(txn.get("amount", 0)),
                    float(txn["balance"]) if txn.get("balance") is not None else None,
                    txn.get("txn_type", "unknown"),
                    txn.get("category"),
                    txn.get("subcategory"),
                    txn.get("method"),
                    bool(txn.get("is_anomaly", False)),
                    txn.get("anomaly_reasons") or [],
                    _vector_literal(embedding) if embedding else None,
                )
                saved_ids.append(str(txn_id))

    return {"statement_id": str(statement_id), "transaction_ids": saved_ids}


async def list_user_transactions(limit: int = 500) -> list[dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT
              t.id::text,
              t.txn_date,
              t.description_raw AS description,
              t.description_masked,
              t.amount,
              t.balance,
              t.txn_type,
              t.category,
              t.subcategory,
              t.categorization_method AS method,
              t.is_anomaly,
              t.anomaly_reasons
            FROM transactions t
            WHERE t.user_id = $1
              AND t.statement_id = (
                SELECT id FROM statements
                WHERE user_id = $1
                ORDER BY uploaded_at DESC
                LIMIT 1
              )
            ORDER BY t.txn_date DESC NULLS LAST, t.created_at DESC
            LIMIT $2
            """,
            uuid.UUID(DEV_USER_ID),
            limit,
        )
    return [_row_to_dict(row) for row in rows]


async def vector_search_transactions(
    query_embedding: list[float],
    limit: int = 8,
) -> list[dict[str, Any]]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT
              id::text,
              txn_date,
              description_masked,
              amount,
              category,
              subcategory,
              1 - (embedding <=> $1::vector) AS similarity
            FROM transactions
            WHERE user_id = $2
              AND embedding IS NOT NULL
              AND statement_id = (
                SELECT id FROM statements
                WHERE user_id = $2
                ORDER BY uploaded_at DESC
                LIMIT 1
              )
            ORDER BY embedding <=> $1::vector
            LIMIT $3
            """,
            _vector_literal(query_embedding),
            uuid.UUID(DEV_USER_ID),
            limit,
        )
    return [_row_to_dict(row) for row in rows]


async def save_chat_message(
    *,
    role: str,
    content: str,
    retrieved_txn_ids: list[str] | None = None,
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO chat_messages (user_id, role, content, retrieved_txn_ids)
            VALUES ($1, $2, $3, $4::uuid[])
            """,
            uuid.UUID(DEV_USER_ID),
            role,
            content,
            [uuid.UUID(x) for x in (retrieved_txn_ids or [])],
        )


async def save_insights(insights: list[dict[str, Any]], health: dict[str, Any]) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        async with conn.transaction():
            for insight in insights:
                await conn.execute(
                    """
                    INSERT INTO insights (user_id, insight_type, title, body, severity, metadata)
                    VALUES ($1, $2, $3, $4, $5, $6::jsonb)
                    """,
                    uuid.UUID(DEV_USER_ID),
                    insight.get("insight_type", "general"),
                    insight.get("title", "Insight"),
                    insight.get("body", ""),
                    insight.get("severity", "info"),
                    json.dumps(insight.get("metadata") or {}),
                )
            await conn.execute(
                """
                INSERT INTO financial_scores (user_id, score, label, components)
                VALUES ($1, $2, $3, $4::jsonb)
                """,
                uuid.UUID(DEV_USER_ID),
                int(health.get("score", 0)),
                health.get("label", "Unknown"),
                json.dumps(health.get("components") or {}),
            )
