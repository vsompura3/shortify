from fastapi import FastAPI

from app.routes.system import router as system_router
from app.routes.urls import router as urls_router

app = FastAPI(
    title="Shortify API",
    description="A simple URL shortening service built with FastAPI.",
    version="1.0.0",
)

# Register system routes before URL routes so literal paths like /health
# take precedence over the dynamic /{short_code} redirect route.
app.include_router(system_router)
app.include_router(urls_router)
