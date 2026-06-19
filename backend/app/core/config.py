from typing import Literal
from pydantic import field_validator
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "INAI API"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Comma-separated list of allowed CORS origins. Use "*" only for local dev.
    CORS_ORIGINS: str = "*"

    @property
    def cors_origins_list(self) -> list[str]:
        raw = (self.CORS_ORIGINS or "").strip()
        if not raw or raw == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, value):
        if isinstance(value, str) and value.lower() in {"release", "prod", "production"}:
            return False
        return value

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://inai:inaipass@postgres:5432/inai"

    # Redis
    REDIS_URL: str = "redis://:inairedis@redis:6379/0"

    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # LLM providers
    LLM_PROVIDER: Literal["openrouter", "openai"] = "openrouter"
    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_MODEL: str = "google/gemini-2.5-flash"
    OPENROUTER_URL: str = "https://openrouter.ai/api/v1/chat/completions"
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4.1-mini"
    OPENAI_RESPONSES_URL: str = "https://api.openai.com/v1/responses"

    # Enrichment APIs
    PDL_API_KEY: str | None = None
    SERPAPI_API_KEY: str | None = None
    VALUE_SERP_API_KEY: str | None = None
    GNEWS_API_KEY: str | None = None
    GOOGLE_API_KEY: str | None = None
    GOOGLE_CSE_ID: str | None = None
    APIFY_API_TOKEN: str | None = None
    HUGGINGFACE_READ_TOKEN: str | None = None
    HUGGINGFACE_WRITE_TOKEN: str | None = None
    INSTAGRAM_CLIENT_USERNAME: str | None = None
    INSTAGRAM_CLIENT_PASSWORD: str | None = None
    SCRAPLING_LOCAL_PATH: str | None = None
    ADMIN_BOOTSTRAP_TOKEN: str | None = None

    # Email (Gmail SMTP)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_NAME: str = "INAI"

    # Storage
    UPLOAD_DIR: str = "/app/uploads"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
