"""Ollama client for chat + embeddings. Gracefully degrades when Ollama is offline."""

from __future__ import annotations

import httpx

from app.config import get_settings

DEV_USER_ID = "00000000-0000-4000-8000-000000000001"


async def ollama_available() -> bool:
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            res = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
            return res.is_success
    except httpx.HTTPError:
        return False


async def embed_text(text: str) -> list[float] | None:
    settings = get_settings()
    if not text.strip():
        return None

    payload = {"model": settings.ollama_embed_model, "prompt": text}
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            res = await client.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/embeddings",
                json=payload,
            )
            if not res.is_success:
                return None
            data = res.json()
            embedding = data.get("embedding")
            if isinstance(embedding, list) and embedding:
                return [float(v) for v in embedding]
    except httpx.HTTPError:
        return None
    return None


async def chat_completion(system: str, user: str) -> str | None:
    settings = get_settings()
    payload = {
        "model": settings.ollama_chat_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            res = await client.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/chat",
                json=payload,
            )
            if not res.is_success:
                return None
            data = res.json()
            message = data.get("message") or {}
            content = message.get("content")
            return content if isinstance(content, str) else None
    except httpx.HTTPError:
        return None
