import uvicorn
from fastapi import FastAPI

from app.config import settings
from app.routes.system import router as system_router
from app.routes.urls import router as urls_router

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    debug=settings.debug,
)

# Register system routes before URL routes so literal paths like /health
# take precedence over the dynamic /{short_code} redirect route.
app.include_router(system_router)
app.include_router(urls_router)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
