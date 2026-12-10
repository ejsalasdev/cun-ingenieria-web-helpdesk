from typing import Annotated

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, Field

from helpdesk_api.api.dependencies import EquipmentServiceDep
from helpdesk_api.models.equipment import Equipment, EquipmentCategory
from helpdesk_api.schemas.equipment import EquipmentCreate, EquipmentResponse, EquipmentUpdate

router = APIRouter(prefix="/equipments", tags=["Equipments"])


class EquipmentQueryParams(BaseModel):
    """Query parameters for filtering and paginating equipment."""

    client_id: int | None = Field(default=None, gt=0)
    category: EquipmentCategory | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=200)


@router.get(
    "",
    response_model=list[EquipmentResponse],
    summary="Listar equipos registrados",
)
def list_equipments(
    service: EquipmentServiceDep,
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
)
def get_equipment(equipment_id: int, service: EquipmentServiceDep) -> Equipment:
    """Retrieve a single equipment record by its identifier."""
    return service.get_equipment(equipment_id)


@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo equipo",
)
def create_equipment(payload: EquipmentCreate, service: EquipmentServiceDep) -> Equipment:
    """Register a new hardware device for a client."""
    return service.create_equipment(payload)


@router.patch(
    "/{equipment_id}",
    response_model=EquipmentResponse,
    summary="Actualizar equipo parcialmente",
)
def update_equipment(
    equipment_id: int,
    payload: EquipmentUpdate,
    service: EquipmentServiceDep,
) -> Equipment:
    """Update an existing equipment record."""
    return service.update_equipment(equipment_id, payload)


@router.delete(
    "/{equipment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar equipo",
)
def delete_equipment(equipment_id: int, service: EquipmentServiceDep) -> None:
    """Delete an equipment record."""
    service.delete_equipment(equipment_id)
