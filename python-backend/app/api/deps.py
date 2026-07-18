from fastapi import Header, HTTPException, status

from app.config import get_settings


def verify_internal_secret(
    x_internal_secret: str | None = Header(default=None, alias="X-Internal-Secret"),
) -> None:
    """Route Handlers call FastAPI with a shared secret. Never expose to the browser."""
    settings = get_settings()
    if not x_internal_secret or x_internal_secret != settings.ai_backend_internal_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid internal secret",
        )
