import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.url import URL
from app.schemas.url import URLCreate, URLResponse

router = APIRouter(tags=["URLs"])


def _get_url_by_short_code(short_code: str, db: Session) -> URL:
    """Fetch a URL record by its short code or raise a 404 HTTPException."""
    statement = select(URL).where(URL.short_code == short_code)
    url = db.scalar(statement)
    if url is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short code not found",
        )
    return url


@router.post(
    "/api/v1/urls",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_url(payload: URLCreate, db: Annotated[Session, Depends(get_db)]):
    short_code = secrets.token_urlsafe(settings.short_code_bytes)
    new_url = URL(
        original_url=str(payload.original_url),
        short_code=short_code,
    )
    db.add(new_url)
    db.commit()
    db.refresh(new_url)
    return new_url


@router.get("/api/v1/urls", response_model=list[URLResponse])
def get_urls(
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
):
    statement = select(URL).order_by(URL.id.asc()).offset(skip).limit(limit)
    urls = db.scalars(statement).all()
    return urls


@router.get("/api/v1/urls/{short_code}", response_model=URLResponse)
def get_url(short_code: str, db: Annotated[Session, Depends(get_db)]):
    return _get_url_by_short_code(short_code, db)


@router.get("/{short_code}")
def redirect_url(short_code: str, db: Annotated[Session, Depends(get_db)]):
    url = _get_url_by_short_code(short_code, db)
    return RedirectResponse(url.original_url, status_code=status.HTTP_302_FOUND)
