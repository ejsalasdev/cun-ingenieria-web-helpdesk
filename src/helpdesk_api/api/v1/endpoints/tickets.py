from typing import Annotated

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, Field

from helpdesk_api.api.dependencies import TicketServiceDep
from helpdesk_api.models.ticket import Ticket, TicketPriority, TicketStatus
from helpdesk_api.schemas.ticket import TicketCreate, TicketResponse, TicketUpdate

router = APIRouter(prefix="/tickets", tags=["Tickets"])


class TicketQueryParams(BaseModel):
    """Query parameters for filtering and paginating maintenance tickets."""

    equipment_id: int | None = Field(default=None, gt=0)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=200)


@router.get(
    "",
    response_model=list[TicketResponse],
    summary="Listar tickets de mantenimiento",
)
def list_tickets(
    service: TicketServiceDep,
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
)
def get_ticket(ticket_id: int, service: TicketServiceDep) -> Ticket:
    """Retrieve a single maintenance ticket by its identifier."""
    return service.get_ticket(ticket_id)


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo ticket de mantenimiento",
)
def create_ticket(payload: TicketCreate, service: TicketServiceDep) -> Ticket:
    """Open a new maintenance ticket for a registered device."""
    return service.create_ticket(payload)


@router.patch(
    "/{ticket_id}",
    response_model=TicketResponse,
    summary="Actualizar ticket de mantenimiento",
)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    service: TicketServiceDep,
) -> Ticket:
    """Update ticket status, technician assignment, diagnosis, or cost."""
    return service.update_ticket(ticket_id, payload)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar ticket",
)
def delete_ticket(ticket_id: int, service: TicketServiceDep) -> None:
    """Delete a maintenance ticket."""
    service.delete_ticket(ticket_id)
