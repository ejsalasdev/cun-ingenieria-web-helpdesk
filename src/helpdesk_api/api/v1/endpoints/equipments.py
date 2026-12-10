from typing import Annotated

from fastapi import APIRouter, Path, Query, status
from pydantic import BaseModel, Field

from helpdesk_api.api.dependencies import AdminUserDep, CurrentUserDep, EquipmentServiceDep
from helpdesk_api.models.equipment import Equipment, EquipmentCategory
from helpdesk_api.schemas.common import ErrorResponse
from helpdesk_api.schemas.equipment import EquipmentCreate, EquipmentResponse, EquipmentUpdate

router = APIRouter(prefix="/equipments", tags=["Equipments"])

_AUTH_RESPONSES: dict[int | str, dict[str, object]] = {
    status.HTTP_401_UNAUTHORIZED: {
        "model": ErrorResponse,
        "description": "Token JWT faltante, inválido o expirado.",
    },
}


class EquipmentQueryParams(BaseModel):
    """Query parameters for filtering and paginating equipment."""

    client_id: int | None = Field(default=None, gt=0, description="Filtrar por ID de cliente")
    category: EquipmentCategory | None = Field(
        default=None, description="Filtrar por categoría de equipo"
    )
    offset: int = Field(default=0, ge=0, description="Desplazamiento inicial")
    limit: int = Field(default=100, ge=1, le=200, description="Máximo de registros")


@router.get(
    "",
    response_model=list[EquipmentResponse],
    summary="Listar equipos registrados",
    description="Lista equipos con filtros opcionales por cliente y categoría.",
    responses=_AUTH_RESPONSES,
)
def list_equipments(
    service: EquipmentServiceDep,
    _user: CurrentUserDep,
    params: Annotated[EquipmentQueryParams, Query()],
) -> list[Equipment]:
    """Return equipment filtered optionally by client or category."""
    return list(
        service.list_equipments(
            client_id=params.client_id,
            category=params.category,
            offset=params.offset,
            limit=params.limit,
        )
    )


@router.get(
    "/{equipment_id}",
    response_model=EquipmentResponse,
    summary="Obtener equipo por ID",
    description="Consulta la ficha técnica de un equipo por su identificador.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def get_equipment(
    equipment_id: Annotated[int, Path(gt=0, description="ID único del equipo")],
    service: EquipmentServiceDep,
    _user: CurrentUserDep,
) -> Equipment:
    """Retrieve a single equipment record by its identifier."""
    return service.get_equipment(equipment_id)


@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo equipo",
    description="Asocia un nuevo equipo a un cliente existente validando serial único.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "El cliente propietario indicado no existe.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": "Ya existe un equipo con ese número de serie.",
        },
    },
)
def create_equipment(
    payload: EquipmentCreate,
    service: EquipmentServiceDep,
    _user: CurrentUserDep,
) -> Equipment:
    """Register a new hardware device for a client."""
    return service.create_equipment(payload)


@router.patch(
    "/{equipment_id}",
    response_model=EquipmentResponse,
    summary="Actualizar equipo parcialmente",
    description="Actualiza datos técnicos, propietario o notas de un equipo existente.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse},
    },
)
def update_equipment(
    equipment_id: Annotated[int, Path(gt=0, description="ID único del equipo")],
    payload: EquipmentUpdate,
    service: EquipmentServiceDep,
    _user: CurrentUserDep,
) -> Equipment:
    """Update an existing equipment record."""
    return service.update_equipment(equipment_id, payload)


@router.delete(
    "/{equipment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar equipo (Solo ADMIN)",
    description="Elimina un equipo y sus tickets asociados. Requiere rol `ADMIN`.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def delete_equipment(
    equipment_id: Annotated[int, Path(gt=0, description="ID único del equipo")],
    service: EquipmentServiceDep,
    _admin: AdminUserDep,
) -> None:
    """Delete an equipment record (ADMIN only)."""
    service.delete_equipment(equipment_id)
