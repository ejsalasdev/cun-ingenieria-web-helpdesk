from collections.abc import Sequence

from helpdesk_api.core.exceptions import EntityNotFoundError, InvalidStatusTransitionError
from helpdesk_api.models.ticket import Ticket, TicketPriority, TicketStatus
from helpdesk_api.repositories.equipment import EquipmentRepositoryProtocol
from helpdesk_api.repositories.ticket import TicketRepositoryProtocol
from helpdesk_api.schemas.ticket import TicketCreate, TicketUpdate

ALLOWED_STATUS_TRANSITIONS: dict[TicketStatus, frozenset[TicketStatus]] = {
    TicketStatus.ABIERTO: frozenset(
        {
            TicketStatus.EN_PROGRESO,
            TicketStatus.ESPERANDO_REPUESTO,
            TicketStatus.RESUELTO,
            TicketStatus.CERRADO,
        }
    ),
    TicketStatus.EN_PROGRESO: frozenset(
        {
            TicketStatus.ESPERANDO_REPUESTO,
            TicketStatus.RESUELTO,
            TicketStatus.CERRADO,
        }
    ),
    TicketStatus.ESPERANDO_REPUESTO: frozenset(
        {
            TicketStatus.EN_PROGRESO,
            TicketStatus.RESUELTO,
            TicketStatus.CERRADO,
        }
    ),
    TicketStatus.RESUELTO: frozenset(
        {
            TicketStatus.EN_PROGRESO,
            TicketStatus.CERRADO,
        }
    ),
    TicketStatus.CERRADO: frozenset(
        {
            TicketStatus.EN_PROGRESO,
        }
    ),
}


class TicketService:
    """Application service for managing help desk maintenance tickets."""

    def __init__(
        self,
        ticket_repo: TicketRepositoryProtocol,
        equipment_repo: EquipmentRepositoryProtocol,
    ) -> None:
        self._ticket_repo = ticket_repo
        self._equipment_repo = equipment_repo

    def list_tickets(
        self,
        *,
        equipment_id: int | None = None,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Ticket]:
        """Return maintenance tickets filtered by optional criteria."""
        return self._ticket_repo.list_filtered(
            equipment_id=equipment_id,
            status=status,
            priority=priority,
            offset=offset,
            limit=limit,
        )

    def get_ticket(self, ticket_id: int) -> Ticket:
        """Retrieve a ticket by ID or raise EntityNotFoundError."""
        ticket = self._ticket_repo.get_by_id(ticket_id)
        if ticket is None:
            raise EntityNotFoundError("Ticket", ticket_id)
        return ticket

    def create_ticket(self, payload: TicketCreate) -> Ticket:
        """Create a new maintenance ticket for an existing piece of equipment."""
        self._ensure_equipment_exists(payload.equipment_id)
        ticket = Ticket(**payload.model_dump())
        return self._ticket_repo.save(ticket)

    def update_ticket(self, ticket_id: int, payload: TicketUpdate) -> Ticket:
        """Update a ticket while enforcing equipment existence and status transitions."""
        ticket = self.get_ticket(ticket_id)
        if payload.equipment_id is not None and payload.equipment_id != ticket.equipment_id:
            self._ensure_equipment_exists(payload.equipment_id)
        if payload.status is not None and payload.status != ticket.status:
            self._validate_status_transition(ticket.status, payload.status)
        return self._ticket_repo.apply_updates(ticket, payload)

    def delete_ticket(self, ticket_id: int) -> None:
        """Delete a maintenance ticket."""
        ticket = self.get_ticket(ticket_id)
        self._ticket_repo.delete(ticket)

    def _ensure_equipment_exists(self, equipment_id: int) -> None:
        if self._equipment_repo.get_by_id(equipment_id) is None:
            raise EntityNotFoundError("Equipment", equipment_id)

    @staticmethod
    def _validate_status_transition(current: TicketStatus, target: TicketStatus) -> None:
        allowed = ALLOWED_STATUS_TRANSITIONS.get(current, frozenset())
        if target not in allowed:
            raise InvalidStatusTransitionError(current=current, target=target)
