from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "local"
    ai_backend_internal_secret: str = "change-me-local-secret"

    database_url: str = "postgresql://spenddna:spenddna_local@localhost:5432/spenddna"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str | None = "http://localhost:9000"
    s3_region: str = "ap-south-1"
    s3_bucket: str = "spenddna-statements"
    s3_access_key_id: str = "spenddna"
    s3_secret_access_key: str = "spenddna_local_minio"
    s3_force_path_style: bool = True

    queue_mode: str = "local"  # local | aws
    aws_sqs_queue_url: str | None = None

    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "qwen2.5:7b"
    ollama_embed_model: str = "nomic-embed-text"
    embedding_dim: int = 384

    max_upload_bytes: int = 20 * 1024 * 1024

    cognito_issuer: str | None = None
    cognito_jwks_url: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
