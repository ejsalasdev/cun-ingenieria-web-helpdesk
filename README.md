## Roadmap y Expansión del Proyecto

Para escalar esta API manteniendo baja complejidad ciclomática, alta cobertura de pruebas y cumplimiento estricto de los principios **SOLID**, la evolución del repositorio se estructura en cuatro fases:

---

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

---

### 2. Seguridad y Control de Acceso

* **Autenticación JWT + OAuth2 (`PyJWT` / `pwdlib`):**
  * Protección de endpoints de escritura (`POST`, `PATCH`, `DELETE`) mediante inyección de dependencias (`Depends(get_current_user)`).
* **Control de Acceso Basado en Roles (RBAC):**
  * Dependencias declarativas reutilizables (`require_role("ADMIN")`) para operaciones críticas como eliminación de clientes o baja definitiva de equipos.
* **Auditoría y Borrado Lógico (`AuditMixin`):**
  * Mixin base en SQLAlchemy 2.0 con `created_at`, `updated_at`, `created_by` y soporte para *soft delete* (`is_active`, `deleted_at`) para preservar la integridad referencial histórica.

---

### 3. Persistencia, Migraciones y Rendimiento

* **Migraciones Versionadas con Alembic:**
  * Sustitución de `Base.metadata.create_all()` por migraciones controladas (`uv run alembic revision --autogenerate`) ejecutadas en el arranque del contenedor.
* **Paginación, Filtros y Ordenamiento Estandarizados:**
  * Esquema genérico `Page[T]` en Pydantic v2 con metadatos (`total`, `items`, `page`, `pages`).
  * Filtros dinámicos por estado, prioridad, número de serie del equipo y rango de fechas.
* **Procesamiento Asíncrono:**
  * Integración de `BackgroundTasks` (o **Taskiq / Celery + Redis**) para envío de notificaciones por correo o webhooks ante cambios de estado o vencimiento de SLA.

---

### 4. Arquitectura SOLID y Calidad de Código

* **Patrón Repository + Unit of Work (UoW):**
  * Aislamiento total de consultas SQLAlchemy en repositorios (`TicketRepository`, `EquipmentRepository`) y manejo transaccional en servicios (`TicketService`), manteniendo los *routers* limitados a validación HTTP y serialización.
* **Máquina de Estados Declarativa:**
  * Uso de diccionarios de transiciones permitidas en lugar de condicionales anidados (`if/elif`) para mantener la complejidad ciclomática dentro de los umbrales configurados en Ruff.
* **Pruebas de Integración y Contratos:**
  * Suite de pruebas en `pytest` contra instancias aisladas de PostgreSQL verificando casos borde, permisos RBAC y transiciones inválidas, sincronizada con la colección en `bruno/`.
