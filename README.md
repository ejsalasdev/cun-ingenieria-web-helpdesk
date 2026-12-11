# ESM Soluciones — Help Desk & Mantenimiento API

API RESTful construida con **FastAPI**, **SQLAlchemy 2.0**, **PostgreSQL**, **uv** y **Ruff** (reglas estrictas de calidad, complejidad ciclomática máxima de 6 y principios SOLID) para la gestión de clientes, equipos (computadores, portátiles, impresoras, redes) y órdenes de mantenimiento.

- **Producción (GCP Cloud Run + SSL):** https://api.esmsoluciones.lat
- **Documentación Interactiva (Swagger UI):** https://api.esmsoluciones.lat/docs
- **Frontend Asociado:** https://github.com/ejsalasdev/cun-web-helpdesk-front (desplegado en https://esmsoluciones.lat)

---

## Arquitectura y Stack

- **Framework Web:** FastAPI + Pydantic v2 + Uvicorn
- **Persistencia:** SQLAlchemy 2.0 + `psycopg` v3 sobre PostgreSQL 16 (**Neon** en producción, Docker en local)
- **Seguridad:** Autenticación **OAuth2 / JWT (`PyJWT`)**, hash de contraseñas con **scrypt** y control de acceso basado en roles (**RBAC**: `ADMIN` / `TECNICO`)
- **Calidad Estática:** **Ruff** (`C90` complejidad máx. 6, `PL`, `ANN`, `D`, `S`, `TRY`) + **Pytest**
- **CI/CD:** GitHub Actions → Artifact Registry / Cloud Build → **Google Cloud Run** (`us-east1`)

Consulta el detalle completo en [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Ejecución Rápida en Local

### Opción 1: Docker Compose (API + PostgreSQL)

```bash
git clone https://github.com/ejsalasdev/cun-web-helpdesk-back.git
cd cun-web-helpdesk-back
cp .env.example .env
docker compose up -d --build
```

- Swagger UI: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health
- PostgreSQL (puerto en host): `localhost:5433` (`helpdesk` / `helpdesk` / `helpdesk_db`)

### Opción 2: Desarrollo local con `uv`

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

---

## Roadmap y Expansión del Proyecto

Para escalar esta API manteniendo baja complejidad ciclomática, alta cobertura de pruebas y cumplimiento estricto de los principios **SOLID**, la evolución del repositorio se estructura en cuatro fases:

### 1. Expansión del Dominio Funcional (Reglas de Negocio)

* **Historial y Bitácora de Tickets (`TicketActivity` / `TicketComment`):**
  * Registro inmutable de cada transición de estado (`ABIERTO` -> `EN_PROGRESO` -> `RESUELTO` -> `CERRADO`), diagnósticos técnicos y repuestos utilizados.
  * Eliminación de sobrescrituras destructivas sobre los campos de notas del ticket.
* **Gestión de Técnicos y Asignaciones (`Technician`):**
  * Separación de usuarios del sistema por roles (`ADMIN`, `TECNICO`, `RECEPCION`).
  * Validación de reglas de capacidad en la capa de servicio (ej. límite máximo de tickets críticos abiertos por técnico).
* **Ciclo de Vida y Garantía de Equipos:**
  * Estados operativos del activo (`OPERATIVO`, `EN_TALLER`, `DADO_DE_BAJA`) sincronizados automáticamente mediante eventos de dominio al abrir o cerrar tickets.
  * Cálculo automático de vencimiento de garantía y alertas de mantenimiento preventivo según la fecha del último servicio.
* **Métricas y Reportes (`/api/v1/metrics`):**
  * Consultas de agregación optimizadas para obtener **MTTR** (Tiempo Medio de Resolución), volumen de incidencias por tipo de equipo y clientes con mayor tasa de recurrencia.

### 2. Seguridad y Control de Acceso (Implementado v1 + Evolución)

* **Autenticación JWT + OAuth2 (`PyJWT` + `scrypt`):** Protección de rutas de negocio con `OAuth2PasswordBearer` y rotación obligatoria de contraseñas temporales (`must_change_password`).
* **Control de Acceso Basado en Roles (RBAC):** Dependencias declarativas (`AdminUserDep`) para restringir operaciones destructivas (`DELETE`) y creación de usuarios exclusivamente a `ADMIN`.
* **Auditoría y Borrado Lógico (`AuditMixin`):** Evolución hacia *soft delete* (`is_active`, `deleted_at`) para preservar la integridad referencial histórica.

### 3. Persistencia, Migraciones y Rendimiento

* **Migraciones Versionadas con Alembic:** Sustitución de `Base.metadata.create_all()` por migraciones controladas (`uv run alembic revision --autogenerate`).
* **Paginación, Filtros y Ordenamiento Estandarizados:** Esquema genérico `Page[T]` en Pydantic v2 con metadatos (`total`, `items`, `page`, `pages`).
* **Procesamiento Asíncrono:** Integración de `BackgroundTasks` (o Taskiq / Celery + Redis) para notificaciones por correo ante cambios de estado o vencimiento de SLA.

### 4. Arquitectura SOLID y Calidad de Código

* **Patrón Repository + Protocol (DIP):** Aislamiento total de consultas SQLAlchemy en repositorios (`TicketRepository`, `EquipmentRepository`, `ClientRepository`, `UserRepository`) desacoplados mediante `Protocol`.
* **Máquina de Estados Declarativa:** Uso de diccionarios de transiciones permitidas (`ALLOWED_STATUS_TRANSITIONS`) en lugar de condicionales anidados (`if/elif`) para mantener la complejidad ciclomática dentro de los umbrales de Ruff.
* **Pruebas de Integración y Contratos:** Suite de pruebas en `pytest` verificando casos borde, permisos RBAC y transiciones inválidas, complementada con la colección en `bruno/`.
