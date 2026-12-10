from typing import Annotated

from fastapi import APIRouter, Path, Query, status
from pydantic import BaseModel, Field

from helpdesk_api.api.dependencies import AdminUserDep, CurrentUserDep, TicketServiceDep
from helpdesk_api.models.ticket import Ticket, TicketPriority, TicketStatus
from helpdesk_api.schemas.common import ErrorResponse
from helpdesk_api.schemas.ticket import TicketCreate, TicketResponse, TicketUpdate

router = APIRouter(prefix="/tickets", tags=["Tickets"])

_AUTH_RESPONSES: dict[int | str, dict[str, object]] = {
    status.HTTP_401_UNAUTHORIZED: {
        "model": ErrorResponse,
        "description": "Token JWT faltante, inválido o expirado.",
    },
}


class TicketQueryParams(BaseModel):
    """Query parameters for filtering and paginating maintenance tickets."""

    equipment_id: int | None = Field(default=None, gt=0, description="Filtrar por ID de equipo")
    status: TicketStatus | None = Field(default=None, description="Filtrar por estado")
    priority: TicketPriority | None = Field(default=None, description="Filtrar por prioridad")
    offset: int = Field(default=0, ge=0, description="Desplazamiento inicial")
    limit: int = Field(default=100, ge=1, le=200, description="Máximo de registros")


@router.get(
    "",
    response_model=list[TicketResponse],
    summary="Listar tickets de mantenimiento",
    description="Retorna órdenes de servicio ordenadas de la más reciente a la más antigua.",
    responses=_AUTH_RESPONSES,
)
def list_tickets(
    service: TicketServiceDep,
    _user: CurrentUserDep,
    params: Annotated[TicketQueryParams, Query()],
) -> list[Ticket]:
    """Return maintenance tickets filtered by equipment, status, or priority."""
    return list(
        service.list_tickets(
            equipment_id=params.equipment_id,
            status=params.status,
            priority=params.priority,
            offset=params.offset,
            limit=params.limit,
        )
    )


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
    summary="Obtener ticket por ID",
    description="Consulta el detalle completo de una orden de mantenimiento.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def get_ticket(
    ticket_id: Annotated[int, Path(gt=0, description="ID único del ticket")],
    service: TicketServiceDep,
    _user: CurrentUserDep,
) -> Ticket:
    """Retrieve a single maintenance ticket by its identifier."""
    return service.get_ticket(ticket_id)


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo ticket de mantenimiento",
    description="Abre un ticket en estado `ABIERTO` asociado a un equipo registrado.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "El equipo especificado no existe.",
        },
    },
)
def create_ticket(
    payload: TicketCreate,
    service: TicketServiceDep,
    _user: CurrentUserDep,
) -> Ticket:
    """Open a new maintenance ticket for a registered device."""
    return service.create_ticket(payload)


@router.patch(
    "/{ticket_id}",
    response_model=TicketResponse,
    summary="Actualizar ticket de mantenimiento",
    description=(
        "Actualiza diagnóstico, técnico, costo o estado. Valida transiciones de estado permitidas "
        "(ej. un ticket `CERRADO` solo puede reabrirse a `EN_PROGRESO`, no a `ABIERTO`)."
    ),
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ErrorResponse,
            "description": "Transición de estado inválida o datos de entrada incorrectos.",
        },
    },
)
def update_ticket(
    ticket_id: Annotated[int, Path(gt=0, description="ID único del ticket")],
    payload: TicketUpdate,
    service: TicketServiceDep,
    _user: CurrentUserDep,
) -> Ticket:
    """Update ticket status, technician assignment, diagnosis, or cost."""
    return service.update_ticket(ticket_id, payload)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar ticket (Solo ADMIN)",
    description="Elimina una orden de mantenimiento. Operación restringida al rol `ADMIN`.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def delete_ticket(
    ticket_id: Annotated[int, Path(gt=0, description="ID único del ticket")],
    service: TicketServiceDep,
    _admin: AdminUserDep,
) -> None:
    """Delete a maintenance ticket (ADMIN only)."""
    service.delete_ticket(ticket_id)
