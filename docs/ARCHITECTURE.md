# Guía de Arquitectura, Despliegue y Validación — ESM Soluciones (Backend)

**Proyecto:** ESM Soluciones — Plataforma Corporativa y Sistema Help Desk  
**Asignatura:** Ingeniería Web (Ficha 55529) | **Docente:** Ing. Pedro Daniel Ospina Arias  
**Equipo:** Edgar José Salas Suarez · John Edisson Mateus Corba · Sebastián Mesa Galeano

---

## 1. Arquitectura Cloud y Componentes

```mermaid
flowchart LR
    User["Navegador Web"] -->|HTTPS| FH["Firebase Hosting<br/>esmsoluciones.lat"]
    FH -->|"REST JSON + JWT Bearer"| CR["GCP Cloud Run<br/>api.esmsoluciones.lat"]
    CR -->|"SQLAlchemy 2.0 + psycopg3 (SSL)"| NEON[("Neon PostgreSQL 16<br/>us-east-1 Free Tier")]
```

### Capas Internas de la API (`src/helpdesk_api/`)
1. **API / Presentación (`api/v1/endpoints/`):** Routers FastAPI delgados (`health`, `auth`, `clients`, `equipments`, `tickets`), documentación OpenAPI 3.1 y manejo centralizado de excepciones (`401`, `403`, `404`, `409`, `422`).
2. **Servicios (`services/`):** Reglas de negocio puras (unicidad de correo y serial, existencia de llaves foráneas, máquina de estados declarativa). Dependen de contratos `Protocol` (Inversión de Dependencias).
3. **Repositorios (`repositories/`):** Repositorio base genérico `SQLAlchemyRepository` + repositorios especializados por entidad.
4. **Dominio y Contratos (`models/` y `schemas/`):** Modelos SQLAlchemy 2.0 y esquemas Pydantic v2 con validación estricta.

---

## 2. Modelo Entidad-Relación (PostgreSQL)

```mermaid
erDiagram
    USERS {
        int id PK
        varchar full_name
        varchar email UK
        varchar hashed_password
        enum role "ADMIN | TECNICO"
        boolean is_active
        boolean must_change_password
        timestamptz created_at
    }
    CLIENTS {
        int id PK
        varchar name
        varchar email UK
        varchar phone
        enum client_type "PERSONA | EMPRESA"
        varchar address
        timestamptz created_at
    }
    EQUIPMENTS {
        int id PK
        int client_id FK
        enum category "COMPUTADOR | PORTATIL | IMPRESORA | RED | OTRO"
        varchar brand
        varchar model
        varchar serial_number UK
        varchar notes
        timestamptz created_at
    }
    TICKETS {
        int id PK
        int equipment_id FK
        varchar title
        text description
        enum status "ABIERTO | EN_PROGRESO | ESPERANDO_REPUESTO | RESUELTO | CERRADO"
        enum priority "BAJA | MEDIA | ALTA | CRITICA"
        varchar assigned_technician
        text diagnosis
        numeric estimated_cost
        timestamptz created_at
        timestamptz updated_at
    }
    CLIENTS ||--o{ EQUIPMENTS : "posee"
    EQUIPMENTS ||--o{ TICKETS : "genera"
```

---

## 3. Preparación y Ejecución Local

### 3.1 Requisitos Previos
- **Git**, **Python 3.13** y **`uv`** (Astral)
- **Docker** y **Docker Compose**
- **Node.js 20+** (para ejecutar el frontend en paralelo)

### 3.2 Clonación de Repositorios (Polyrepo)
```bash
git clone https://github.com/ejsalasdev/cun-web-helpdesk-back.git
cd cun-web-helpdesk-back

# En paralelo para el Frontend:
git clone https://github.com/ejsalasdev/cun-web-helpdesk-front.git
cd cun-web-helpdesk-front
```

### 3.3 Variables de Entorno (`.env`)
```env
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg://helpdesk:helpdesk@localhost:5433/helpdesk_db
JWT_SECRET_KEY=clave_secreta_desarrollo_local_2026
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=120
SEED_ON_STARTUP=true
CORS_ORIGINS=["http://localhost:5173","https://esmsoluciones.lat"]
```

### 3.4 Contenedores y Validación Local
```bash
docker compose up -d --build
```
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/api/v1/health
- **PostgreSQL (host):** `localhost:5433` (`helpdesk` / `helpdesk` / `helpdesk_db`)

---

## 4. Auditoría de Calidad (Ruff + Pytest)

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

- **Complejidad ciclomática máxima:** `6` (`mccabe` `C90`).
- **Suite automatizada (`tests/test_api.py`):** 8 pruebas cubriendo acceso público `/health`, bloqueo `401`, login inválido, RBAC `403`, cambio de contraseña temporal, duplicidad `409`, `404` y transición inválida `422`.
- **Colección Bruno API:** Disponible en la carpeta `bruno/` (entornos `Local` y `Cloud`).

---

## 5. Despliegue Automático (CI/CD)

Cada `push` a `main` ejecuta `.github/workflows/backend-cicd.yml`:
1. **`quality-and-tests`:** `uv sync --frozen`, `ruff check .`, `ruff format --check .` y `pytest -v`.
2. **`deploy-cloud-run`:** Autentica mediante `GCP_SA_KEY` y despliega a **Google Cloud Run** (`us-east1`, 1 vCPU, 512 MiB RAM, escala `0–2`) conectado a **Neon PostgreSQL**.
