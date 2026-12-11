# Guía Completa de Implementación, Arquitectura, Despliegue y Validación — ESM Soluciones

**Proyecto:** ESM Soluciones — Plataforma Corporativa y Sistema Help Desk  
**Asignatura:** Ingeniería Web (Ficha 55529) | **Docente:** Ing. Pedro Daniel Ospina Arias  
**Equipo:** Edgar José Salas Suarez · John Edisson Mateus Corba · Sebastián Mesa Galeano

---

## Fase 1: Preparación del Entorno de Desarrollo Local

### Paso 1.1: Instalación de Herramientas Base
1. Instalar **Git** para control de versiones.
2. Instalar **Python 3.13** y el gestor ultrarrápido de entornos y paquetes **`uv`**.
3. Instalar **Node.js 20+** y **`npm`** para el entorno del frontend.
4. Instalar **Docker** y **Docker Compose** para levantar contenedores locales aislados.
5. Instalar **Bruno API Client** para pruebas locales de colección HTTP.

### Paso 1.2: Clonación de los Repositorios Oficiales
1. Clonar el repositorio del **Backend (API REST)**:
   ```bash
   git clone [https://github.com/ejsalasdev/cun-ingenieria-web-helpdesk.git](https://github.com/ejsalasdev/cun-ingenieria-web-helpdesk.git)
   cd cun-ingenieria-web-helpdesk

   Clonar el repositorio del Frontend (SPA Web) en un directorio paralelo:
    Bash

    git clone [https://github.com/ejsalasdev/cun-helpdesk-web.git](https://github.com/ejsalasdev/cun-helpdesk-web.git)
    cd cun-helpdesk-web

Fase 2: Configuración y Ejecución Local del Backend (FastAPI + PostgreSQL)
Paso 2.1: Creación del Archivo de Variables de Entorno (.env)

    Ubicarse en la raíz del proyecto cun-ingenieria-web-helpdesk.

    Crear el archivo .env con la configuración local de base de datos, seguridad JWT, semilla inicial y CORS:
    Fragmento de código

    DATABASE_URL=postgresql://helpdesk:helpdesk@localhost:5433/helpdesk_db
    JWT_SECRET_KEY=clave_secreta_desarrollo_local_2026
    JWT_ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=60
    SEED_ON_STARTUP=true
    CORS_ORIGINS=http://localhost:5173,[https://esmsoluciones.lat](https://esmsoluciones.lat)

Paso 2.2: Despliegue de Contenedores con Docker Compose

    Construir y levantar la API junto con PostgreSQL en segundo plano:
    Bash

    docker compose up -d --build

    Verificar que al iniciar con SEED_ON_STARTUP=true se creen automáticamente las tablas y los datos iniciales idempotentes (usuarios operadores, 3 clientes, 5 equipos y 5 tickets).

    Validar los puntos de acceso locales:

        Swagger UI (OpenAPI 3.1): http://localhost:8000/docs

        ReDoc: http://localhost:8000/redoc

        Health Check: http://localhost:8000/api/v1/health

        Base de Datos PostgreSQL (puerto host): localhost:5433 (helpdesk / helpdesk / helpdesk_db)

Paso 2.3: Auditoría de Calidad de Código y Pruebas Automatizadas

    Sincronizar dependencias en el entorno virtual local:
    Bash

    uv sync

    Ejecutar Ruff para verificar reglas estrictas de calidad, principios SOLID y complejidad ciclomática máxima de 6:
    Bash

    uv run ruff check .

    Verificar el formato estándar del código fuente:
    Bash

    uv run ruff format --check .

    Ejecutar la suite completa de pruebas automatizadas con Pytest:
    Bash

    uv run pytest -v

Paso 2.4: Ejecución de Pruebas de Contrato con Bruno API

    Abrir Bruno y seleccionar Open Collection.

    Importar la carpeta bruno/ ubicada en la raíz de cun-ingenieria-web-helpdesk.

    Seleccionar el entorno Local en el selector superior derecho.

    Ejecutar la petición POST /api/v1/auth/login para obtener el token JWT y validar cada módulo (Health, Auth, Clients, Equipments, Tickets).

Fase 3: Configuración y Ejecución Local del Frontend (React 19 + Vite 8)
Paso 3.1: Configuración de Variables de Entorno

    Ubicarse en la raíz del proyecto cun-helpdesk-web.

    Crear el archivo .env apuntando al servidor backend local:
    Fragmento de código

    VITE_API_BASE_URL=http://localhost:8000/api/v1

Paso 3.2: Instalación, Linter y Servidor de Desarrollo

    Instalar las dependencias del proyecto:
    Bash

    npm install

    Ejecutar el linter estricto Oxlint para validar calidad de código TypeScript/React:
    Bash

    npm run lint

    Iniciar el servidor de desarrollo con Vite 8:
    Bash

    npm run dev

    Verificar las rutas SPA mediante History API:

        Sitio Público Corporativo: http://localhost:5173/

        Portal Operativo (Login y Gestión Help Desk): http://localhost:5173/portal

Fase 4: Aprovisionamiento de Base de Datos Cloud (Neon Serverless Postgres)
Paso 4.1: Creación del Proyecto en Neon

    Ingresar a Neon (https://neon.tech) con el plan gratuito (Free Plan).

    Crear el proyecto en la región AWS US East 1 (us-east-1) (N. Virginia) para minimizar latencia con Google Cloud Run.

    Obtener la cadena de conexión con Connection Pooler activo y cifrado obligatorio (sslmode=require).

Paso 4.2: Definición del Esquema Relacional (DDL SQL)

    Verificar en la consola SQL de Neon la creación de los tipos enumerados (user_role_enum, client_type_enum, equipment_category_enum, ticket_status_enum, ticket_priority_enum) y las 4 tablas relacionales con llaves foráneas e índices:

SQL

CREATE TABLE users (
    id SERIAL NOT NULL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role user_role_enum NOT NULL,                 -- 'ADMIN' | 'TECNICO'
    is_active BOOLEAN NOT NULL,
    must_change_password BOOLEAN NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE TABLE clients (
    id SERIAL NOT NULL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    phone VARCHAR(30) NOT NULL,
    client_type client_type_enum NOT NULL,        -- 'PERSONA' | 'EMPRESA'
    address VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE TABLE equipments (
    id SERIAL NOT NULL PRIMARY KEY,
    client_id INTEGER NOT NULL REFERENCES clients (id) ON DELETE CASCADE,
    category equipment_category_enum NOT NULL,    -- 'COMPUTADOR' | 'PORTATIL' | 'IMPRESORA' | 'RED' | 'OTRO'
    brand VARCHAR(80) NOT NULL,
    model VARCHAR(100) NOT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    notes VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE TABLE tickets (
    id SERIAL NOT NULL PRIMARY KEY,
    equipment_id INTEGER NOT NULL REFERENCES equipments (id) ON DELETE CASCADE,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    status ticket_status_enum NOT NULL,           -- 'ABIERTO' | 'EN_PROGRESO' | 'ESPERANDO_REPUESTO' | 'RESUELTO' | 'CERRADO'
    priority ticket_priority_enum NOT NULL,       -- 'BAJA' | 'MEDIA' | 'ALTA' | 'CRITICA'
    assigned_technician VARCHAR(120),
    diagnosis TEXT,
    estimated_cost NUMERIC(10, 2),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

Fase 5: Despliegue del Backend en Google Cloud Run
Paso 5.1: Configuración de Proyecto e Infraestructura en GCP

    Crear el proyecto cun-helpdesk-api en Google Cloud Platform (GCP).

    Habilitar las APIs de Cloud Run, Cloud Build y Artifact Registry.

    Crear un repositorio de imágenes Docker en Artifact Registry ubicado en us-east1.

Paso 5.2: Configuración de Variables, Seguridad y Escalado Serverless

    Configurar el servicio helpdesk-api en Google Cloud Run (us-east1) bajo parámetros de capa gratuita (Always Free):

        CPU y Memoria: 1 vCPU y 512 MiB RAM.

        Auto-escalado: Mínimo 0 instancias (escala a cero sin tráfico) y máximo 2 instancias.

        Seguridad del contenedor: Ejecución con usuario sin privilegios (non-root).

    Configurar las variables de entorno y secretos en el servicio:

        DATABASE_URL: URI SSL con Connection Pooler de Neon PostgreSQL.

        JWT_SECRET_KEY: Clave secreta de producción.

        CORS_ORIGINS: https://esmsoluciones.lat

        SEED_ON_STARTUP: true

Paso 5.3: Mapeo de Subdominio Personalizado SSL

    En Cloud Run, ingresar a Domain mappings y vincular api.esmsoluciones.lat al servicio helpdesk-api.

    En el panel de Namecheap DNS, crear el registro CNAME apuntando api hacia ghs.googlehosted.com..

    Esperar el aprovisionamiento automático del certificado SSL/TLS y verificar https://api.esmsoluciones.lat/docs.

Fase 6: Despliegue del Frontend en Firebase Hosting
Paso 6.1: Vinculación y Configuración SPA

    En la consola de Firebase, importar el proyecto cun-helpdesk-api y habilitar Firebase Hosting.

    Configurar las reglas de reescritura en firebase.json para que todas las rutas SPA (/ y /portal) resuelvan hacia /index.html:
    JSON

    {
      "hosting": {
        "public": "dist",
        "ignore": ["firebase.json", "**/.*", "**/node_modules/**"],
        "rewrites": [
          {
            "source": "**",
            "destination": "/index.html"
          }
        ]
      }
    }

Paso 6.2: Compilación de Producción y Dominio Raíz

    Compilar el bundle optimizado (~828 KB) con Vite 8 apuntando a https://api.esmsoluciones.lat/api/v1:
    Bash

    npm run build

    En Firebase Hosting -> Manage site -> Add custom domain, registrar el dominio esmsoluciones.lat.

    Configurar los registros A y TXT proporcionados por Firebase en Namecheap DNS hasta confirmar el estado Connected con certificado SSL activo.

Fase 7: Implementación de Pipelines CI/CD en GitHub Actions
Paso 7.1: Configuración de Secretos en GitHub

    En cun-ingenieria-web-helpdesk (Settings -> Secrets and variables -> Actions), registrar:

        GCP_SA_KEY: Credenciales JSON de la cuenta de servicio con permisos de Cloud Run y Artifact Registry.

        DATABASE_URL: Cadena de conexión a Neon PostgreSQL.

        JWT_SECRET_KEY: Clave secreta JWT.

    En cun-helpdesk-web (Settings -> Secrets and variables -> Actions), registrar:

        FIREBASE_SERVICE_ACCOUNT: Token/JSON de despliegue de Firebase Hosting.

        VITE_API_BASE_URL: https://api.esmsoluciones.lat/api/v1

Paso 7.2: Flujo Automatizado Trunk-Based Development (main)

    Pipeline Backend (Backend CI/CD - FastAPI + Cloud Run):

        Se dispara en cada push a main.

        Ejecuta ruff check, ruff format --check y pytest.

        Construye la imagen Docker, la publica en Artifact Registry y despliega automáticamente en Cloud Run.

    Pipeline Frontend (Frontend CI/CD - React + Firebase Hosting):

        Se dispara en cada push a main.

        Ejecuta oxlint y npm run build (Vite 8).

        Despliega los archivos estáticos en Firebase Hosting con invalidación de caché CDN.

Fase 8: Verificación del Catálogo de Endpoints (/api/v1)

    Health:

        GET /api/v1/health (Público) -> Ping de disponibilidad y conexión SQL a Neon (200).

    Auth:

        POST /api/v1/auth/login (Público) -> Autenticación y emisión de JWT Bearer Token (200, 401).

        GET /api/v1/auth/me (Autenticado) -> Consulta de perfil y bandera must_change_password (200, 401).

        POST /api/v1/auth/change-password (Autenticado) -> Cambio de contraseña temporal o actual (200, 401).

        POST /api/v1/auth/users (Solo ADMIN) -> Registro de nuevos operadores (201, 401, 403, 409).

    Clients:

        GET, POST /api/v1/clients y GET, PATCH, DELETE /api/v1/clients/{id} (ADMIN / TECNICO; DELETE solo ADMIN) -> Gestión de clientes PERSONA/EMPRESA con unicidad de email (200, 201, 204, 401, 403, 404, 409).

    Equipments:

        GET, POST /api/v1/equipments y GET, PATCH, DELETE /api/v1/equipments/{id} (ADMIN / TECNICO; DELETE solo ADMIN) -> Gestión de activos por categoría y serial único (200, 201, 204, 401, 403, 404, 409).

    Tickets:

        GET, POST /api/v1/tickets y GET, PATCH, DELETE /api/v1/tickets/{id} (ADMIN / TECNICO; DELETE solo ADMIN) -> Gestión de órdenes de servicio con máquina de estados y costo estimado (200, 201, 204, 401, 403, 404, 422).

Fase 9: Ejecución de Matriz de Pruebas QA en Producción

    Ingresar a https://api.esmsoluciones.lat/docs y probar los 10 escenarios de validación:

        QA-01: GET /api/v1/health (Público) -> Verificar estado 200.

        QA-02: GET /api/v1/clients (Sin token) -> Verificar rechazo 401.

        QA-03: POST /api/v1/auth/login (Contraseña incorrecta) -> Verificar rechazo 401.

        QA-04: POST /api/v1/auth/login (Credenciales TECNICO) -> Verificar 200 con JWT y must_change_password.

        QA-05: DELETE /api/v1/clients/1 (Token TECNICO) -> Verificar bloqueo RBAC 403.

        QA-06: POST /api/v1/clients (Token ADMIN, email único) -> Verificar creación 201.

        QA-07: POST /api/v1/clients (Token ADMIN, email duplicado) -> Verificar conflicto 409.

        QA-08: GET /api/v1/clients/9999 (Token ADMIN) -> Verificar no encontrado 404.

        QA-09: PATCH /api/v1/tickets/{id} (Token ADMIN, transición CERRADO -> ABIERTO) -> Verificar rechazo de máquina de estados 422.

        QA-10: DELETE /api/v1/clients/{id} (Token ADMIN) -> Verificar eliminación 204.

Fase 10: Gestión de Colaboradores y Trazabilidad en GitHub

    Invitación de Colaboradores:

        El propietario ejsalasdev ingresa a Settings -> Collaborators en ambos repositorios (cun-ingenieria-web-helpdesk y cun-helpdesk-web).

        Agrega los usuarios de GitHub de John Edisson Mateus Corba y Sebastián Mesa Galeano.

    Aceptación de Invitaciones:

        Cada integrante acepta la invitación enviada por GitHub.

    Registro de Commits Individuales:

        Cada integrante clona los repositorios, incorpora sus aportes de documentación (ARCHITECTURE.md, README.md) o pruebas (tests/, bruno/), y realiza el push a main:
        Bash

        git add .
        git commit -m "docs(architecture): agregar guia completa de arquitectura y despliegue"
        git push origin main

    Evidencia Final:

        Verificar en Insights -> Contributors y Commits de ambos repositorios que aparezcan los aportes de los 3 integrantes del equipo.
