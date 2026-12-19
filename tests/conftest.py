import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


def pytest_configure(config):
    """Ensure required environment variables exist when running without `.env`."""
    load_dotenv()
    defaults = {
        "APP_NAME": "Shortify API",
        "APP_VERSION": "1.0.0",
        "APP_DESCRIPTION": "A simple URL shortening service built with FastAPI.",
        "ENVIRONMENT": "test",
        "DEBUG": "false",
        "HOST": "127.0.0.1",
        "PORT": "8000",
        "DATABASE_URL": "sqlite://",
        "DATABASE_ECHO": "false",
        "SHORT_CODE_BYTES": "6",
    }
    for key, value in defaults.items():
        os.environ.setdefault(key, value)


# In-memory SQLite database for tests
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app.database import Base, get_db
    from app.main import app

    # Create fresh tables for this test
    Base.metadata.create_all(bind=test_engine)

    # Replace the application's database dependency
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
