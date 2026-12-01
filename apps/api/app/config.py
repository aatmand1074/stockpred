from __future__ import annotations
from functools import lru_cache
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")  # .env is shared with web vars

    DATA_SOURCE: Literal["mock", "live"] = "mock"
    ALPHA_VANTAGE_KEY: str = Field(default="", repr=False)
    POLYGON_KEY: str = Field(default="", repr=False)
    NEWS_API_KEY: str = Field(default="", repr=False)
    ML_SERVICE_URL: str = "http://localhost:9000"
    RATE_LIMIT: str = "60/minute"
    REDIS_URL: str = ""
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    JWT_SECRET: str = Field(default="dev-only-change-me", repr=False)
    JWT_TTL_HOURS: int = 24
    DATABASE_PATH: str = "stockpred.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
