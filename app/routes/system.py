from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db

router = APIRouter(tags=["System"])


@router.get("/")
def root():
    return {"message": "Welcome to Shortify API!"}


@router.get("/health")
def health_check():
    return {"status": "healthy"}


@router.get("/api/v1/info")
def get_info():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": settings.app_description,
    }


@router.get("/api/v1/about")
def get_about():
    return {
        "author": "Vaibhav Sompura",
        "email": "vsompura3@gmail.com",
        "github": "https://github.com/vsompura3",
        "linkedin": "https://www.linkedin.com/in/vaibhav-sompura/",
    }


@router.get("/api/v1/db-check")
def database_check(db: Annotated[Session, Depends(get_db)]):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result,
    }
