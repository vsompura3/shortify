from app.database import Base
from app.models.url import URL

def test_url_model_is_registered():
    assert "urls" in Base.metadata.tables


def test_url_model_columns():
    columns = URL.__table__.columns

    assert "id" in columns
    assert "original_url" in columns
    assert "short_code" in columns
    assert "created_at" in columns