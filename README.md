# Help Desk & Mantenimiento API

API REST CRUD construida con **FastAPI**, **SQLAlchemy 2.0**, **PostgreSQL**, **uv** y **Ruff** (con reglas estrictas de calidad, complejidad ciclomática y principios SOLID) para la gestión de clientes, equipos (computadores, portátiles, impresoras) y tickets de mantenimiento.

## Levantar con Docker Compose

```bash
docker compose up -d --build
```

- API / Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/api/v1/health
- PostgreSQL (puerto en host): `localhost:5433` (`helpdesk` / `helpdesk` / `helpdesk_db`)

Al iniciar por primera vez (`SEED_ON_STARTUP=true`), la API crea las tablas e inserta datos de prueba de forma idempotente (3 clientes, 5 equipos y 5 tickets).

## Pruebas con Bruno API

Importa la carpeta `bruno/` directamente en **Bruno** y selecciona el entorno `Local`.

## Calidad de código y pruebas locales

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```
