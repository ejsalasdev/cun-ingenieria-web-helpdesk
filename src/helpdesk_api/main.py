import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from helpdesk_api.api.exception_handlers import register_exception_handlers
from helpdesk_api.api.v1.router import api_v1_router
from helpdesk_api.core.config import get_settings
from helpdesk_api.core.database import Base, SessionLocal, engine
from helpdesk_api.db.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize database schema and optional seed data on startup."""
    settings = get_settings()
    Base.metadata.create_all(bind=engine)
    if settings.seed_on_startup:
        with SessionLocal() as db:
            seed_database(db)
    yield


def create_app(*, enable_lifespan: bool = True) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API REST CRUD para gestión de Help Desk y mantenimiento de computadores e impresoras."
        ),
        lifespan=lifespan if enable_lifespan else None,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()


def run() -> None:
    """Run the Uvicorn server using cloud-friendly host and PORT env vars."""
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run("helpdesk_api.main:app", host="0.0.0.0", port=port, reload=False)  # noqa: S104
