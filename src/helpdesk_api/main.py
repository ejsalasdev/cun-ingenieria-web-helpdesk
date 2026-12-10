import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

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
    with engine.begin() as conn:
        if engine.dialect.name == "postgresql":
            conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS "
                    "must_change_password BOOLEAN NOT NULL DEFAULT FALSE"
                )
            )
    if settings.seed_on_startup:
        with SessionLocal() as db:
            seed_database(db)
    yield


OPENAPI_TAGS = [
    {
        "name": "Health",
        "description": "Monitoreo de disponibilidad del servicio y conexión a PostgreSQL.",
    },
    {
        "name": "Auth",
        "description": (
            "Autenticación OAuth2/JWT, cambio de contraseña y gestión de operadores "
            "(`ADMIN` / `TECNICO`). Usa **Authorize** con `edgar.salas@cun.edu.co` (`ADMIN`) "
            "o `john.mateusc@cun.edu.co` / `sebastian.mesag@cun.edu.co` (`TECNICO`)."
        ),
    },
    {
        "name": "Clients",
        "description": "Gestión CRUD de clientes (`PERSONA` y `EMPRESA`).",
    },
    {
        "name": "Equipments",
        "description": "Inventario de computadores, portátiles e impresoras por cliente.",
    },
    {
        "name": "Tickets",
        "description": "Órdenes de mantenimiento con máquina de estados y control de costos.",
    },
]


def create_app(*, enable_lifespan: bool = True) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API RESTful para gestión de Help Desk y mantenimiento de computadores "
            "e impresoras.\n\n"
            "### Autenticación en Swagger UI\n"
            "1. Haz clic en el botón **Authorize** (arriba a la derecha).\n"
            "2. Ingresa **`edgar.salas@cun.edu.co`** / **`Admin123!`** (acceso total) o "
            "**`john.mateusc@cun.edu.co`** / **`Temporal2026!`** (sin permisos `DELETE`).\n"
            "3. Prueba endpoints protegidos y valida respuestas `200`, `201`, `401`, `403`, "
            "`404`, `409` y `422`."
        ),
        openapi_tags=OPENAPI_TAGS,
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
