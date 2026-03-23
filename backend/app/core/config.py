from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # ============================================================
    # ⚠️  GROQ API KEY — loaded from .env
    # ============================================================
    GROQ_API_KEY: str = "your_groq_api_key_here"
    JWT_SECRET: str = "change_this_secret"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    DATABASE_URL: str = "postgresql://codearena:codearena123@postgres:5432/codearena_db"
    REDIS_URL: str = "redis://redis:6379"

    ENVIRONMENT: str = "development"
    BACKEND_PORT: int = 9090

    # LLM settings
    LLM_MODEL: str = "llama-3.3-70b-versatile"
    LLM_MAX_TOKENS: int = 1024
    LLM_TEMPERATURE: float = 0.7

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
