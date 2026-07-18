from fastapi import APIRouter

from app.config import get_settings
from app.llm.ollama import ollama_available

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str | bool]:
    settings = get_settings()
    return {
        "status": "ok",
        "env": settings.app_env,
        "queue_mode": settings.queue_mode,
        "ollama": settings.ollama_base_url,
        "ollama_reachable": await ollama_available(),
    }
