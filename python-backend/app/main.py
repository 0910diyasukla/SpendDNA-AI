from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chat, dashboard, health, insights, jobs, parse
from app.config import get_settings
from app.db import repository
from app.db.pool import close_pool

settings = get_settings()

app = FastAPI(
    title="SpendDNA AI Backend",
    description="PDF parse → privacy mask → categorize → RAG chat → insights",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["health"])
app.include_router(parse.router, prefix="/v1", tags=["parse"])
app.include_router(jobs.router, prefix="/v1", tags=["jobs"])
app.include_router(chat.router, prefix="/v1", tags=["chat"])
app.include_router(insights.router, prefix="/v1", tags=["insights"])
app.include_router(dashboard.router, prefix="/v1", tags=["dashboard"])


@app.on_event("startup")
async def startup() -> None:
    try:
        await repository.ensure_dev_user()
    except Exception:
        pass


@app.on_event("shutdown")
async def shutdown() -> None:
    await close_pool()


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": "spenddna-ai-backend",
        "env": settings.app_env,
        "docs": "/docs",
    }
