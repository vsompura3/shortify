import secrets
from fastapi import FastAPI, Depends, status
from sqlalchemy import text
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


@app.post("/api/v1/urls")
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
