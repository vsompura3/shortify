import os
import sys

import pytest
from pydantic import ValidationError

from app.config import Settings

settings_module = sys.modules["app.config.settings"]

VALID_ENV = {
    "APP_NAME": "Shortify API",
    "APP_VERSION": "1.0.0",
    "APP_DESCRIPTION": "A simple URL shortening service built with FastAPI.",
    "ENVIRONMENT": "development",
    "DEBUG": "false",
    "HOST": "127.0.0.1",
    "PORT": "8000",
    "DATABASE_URL": "postgresql+psycopg://user:pass@localhost:5432/shortify",
    "DATABASE_ECHO": "true",
    "SHORT_CODE_BYTES": "6",
}


def _set_env(monkeypatch, overrides=None):
    for key, value in {**VALID_ENV, **(overrides or {})}.items():
        monkeypatch.setenv(key, value)


def test_settings_loads_all_fields_from_dotenv(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(f'{key}="{value}"' for key, value in VALID_ENV.items()) + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(settings_module, "ENV_FILE", env_file)
    for key in VALID_ENV:
        monkeypatch.delenv(key, raising=False)

    loaded = Settings()

    assert loaded.app_name == "Shortify API"
    assert loaded.app_version == "1.0.0"
    assert loaded.environment == "development"
    assert loaded.debug is False
    assert loaded.host == "127.0.0.1"
    assert loaded.port == 8000
    assert (
        loaded.database_url
        == "postgresql+psycopg://user:pass@localhost:5432/shortify"
    )
    assert loaded.database_echo is True
    assert loaded.short_code_bytes == 6


def test_settings_raises_when_required_env_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    monkeypatch.setattr(settings_module, "ENV_FILE", tmp_path / ".env")
    for key in VALID_ENV:
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ValidationError) as exc_info:
        Settings()

    missing_fields = {err["loc"][0] for err in exc_info.value.errors()}
    assert "database_url" in missing_fields
    assert "port" in missing_fields
    assert "host" in missing_fields


def test_settings_os_env_overrides_dotenv(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(f'{key}="{value}"' for key, value in VALID_ENV.items()) + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(settings_module, "ENV_FILE", env_file)
    monkeypatch.setenv("APP_NAME", "From OS")
    monkeypatch.setenv("PORT", "9000")

    loaded = Settings()

    assert loaded.app_name == "From OS"
    assert loaded.port == 9000


def test_settings_rejects_blank_required_env(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    monkeypatch.setattr(settings_module, "ENV_FILE", tmp_path / ".env")
    _set_env(monkeypatch, {"DATABASE_URL": "   "})

    with pytest.raises(ValidationError):
        Settings()


def test_settings_rejects_invalid_port(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    monkeypatch.setattr(settings_module, "ENV_FILE", tmp_path / ".env")
    _set_env(monkeypatch, {"PORT": "70000"})

    with pytest.raises(ValidationError):
        Settings()


def test_settings_rejects_invalid_short_code_bytes(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", os.environ.copy())
    monkeypatch.setattr(settings_module, "ENV_FILE", tmp_path / ".env")
    _set_env(monkeypatch, {"SHORT_CODE_BYTES": "2"})

    with pytest.raises(ValidationError):
        Settings()
