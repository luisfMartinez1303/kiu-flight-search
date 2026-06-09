"""Application settings."""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables.

    Input:
        Environment variables or .env file.
    Output:
        Validated settings instance.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    events_api_url: str = Field(
        default="http://localhost:8001",
    )
    http_timeout_seconds: float = Field(default=5.0, ge=0.1)
    cache_ttl_seconds: int = Field(default=60, ge=0)
    log_level: str = Field(default="INFO")
    app_name: str = Field(default="flight-journeys")
    app_version: str = Field(default="0.1.0")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Returns the cached Settings instance.

    Output:
        Settings instance.
    Raises:
        RuntimeError: when environment validation fails.
    """
    try:
        return Settings()
    except Exception as exc:
        raise RuntimeError("Invalid application settings") from exc
