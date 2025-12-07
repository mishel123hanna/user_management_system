from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core.config import settings
from app.db.config import create_db_and_tables
from app.users.routes import user_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.ENVIRONMENT in {"development", "dev", "test"}:
        create_db_and_tables()
    yield


app = FastAPI(
    lifespan=lifespan,
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.API_VERSION,
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    docs_url=f"{settings.API_PREFIX}/docs",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    contact={
        "name": settings.CONTACT_NAME,
        "url": settings.CONTACT_URL,
        "email": settings.CONTACT_EMAIL,
    },
)

app.include_router(user_router, tags=["Authentication"])


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
