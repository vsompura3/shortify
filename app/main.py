import secrets
from fastapi import FastAPI, Depends, status, Query, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy import text, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.url import URL
from app.schemas.url import URLCreate, URLResponse

app = FastAPI(
    title="Shortify API",
    description="A simple URL shortening service built with FastAPI.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "Welcome to Shortify API!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/v1/info")
def get_info():
    return {
        "name": "Shortify API",
        "version": "1.0.0",
        "description": "A simple URL shortening service built with FastAPI.",
    }


@app.get("/api/v1/about")
def get_about():
    return {
        "author": "Vaibhav Sompura",
        "email": "vsompura3@gmail.com",
        "github": "https://github.com/vsompura3",
        "linkedin": "https://www.linkedin.com/in/vaibhav-sompura/",
    }


@app.get("/api/v1/db-check")
def database_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result,
    }


@app.post("/api/v1/urls", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
def create_url(payload: URLCreate, db: Session = Depends(get_db)):
    short_code = secrets.token_urlsafe(6)
    new_url = URL(
      original_url = str(payload.original_url),
      short_code = short_code
    )
    db.add(new_url)
    db.commit()
    db.refresh(new_url)
    return new_url

@app.get("/api/v1/urls", response_model=list[URLResponse])
def get_urls(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    statement = select(URL).order_by(URL.id.asc()).offset(skip).limit(limit)
    urls = db.scalars(statement).all()
    return urls


@app.get("/api/v1/urls/{short_code}", response_model=URLResponse)
def get_url(short_code: str, db: Session = Depends(get_db)):
      statement = select(URL).where(URL.short_code == short_code)
      url = db.scalar(statement)
      if url is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short code not found")
      return url

@app.get("/{short_code}")
def redirect_url(short_code: str, db: Session = Depends(get_db)):
    statement = select(URL).where(URL.short_code == short_code)
    url = db.scalar(statement)
    if url is None:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short code not found")
    return RedirectResponse(url.original_url, status_code=status.HTTP_302_FOUND)
