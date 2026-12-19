import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseModel):
    """Application settings loaded from `.env` and environment variables."""

    app_name: str
    app_version: str
    app_description: str
    environment: str
    debug: bool
    host: str
    port: int = Field(ge=1, le=65535)
    database_url: str
    database_echo: bool
    short_code_bytes: int = Field(ge=4, le=15)

    model_config = ConfigDict(frozen=True)

    @model_validator(mode="before")
    @classmethod
    def _load_from_env(cls, data: Any) -> Any:
        # Load .env without overriding variables already set in the OS environment.
        load_dotenv(ENV_FILE)
        values = dict(data) if isinstance(data, dict) else {}
        env_lookup = {key.upper(): value for key, value in os.environ.items()}

        for field_name in cls.model_fields:
            if field_name not in values and field_name.upper() in env_lookup:
                values[field_name] = env_lookup[field_name.upper()]

        return values

    @field_validator(
        "app_name",
        "app_version",
        "app_description",
        "environment",
        "host",
        "database_url",
    )
    @classmethod
    def _must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be empty")
        return stripped


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings instance."""
    return Settings()


settings = get_settings()
