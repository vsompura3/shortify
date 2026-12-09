from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db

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
