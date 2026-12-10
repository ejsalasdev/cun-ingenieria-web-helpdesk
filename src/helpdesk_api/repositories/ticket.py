from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_api.models.ticket import Ticket, TicketPriority, TicketStatus
from helpdesk_api.repositories.base import CrudRepositoryProtocol, SQLAlchemyRepository


class TicketRepositoryProtocol(CrudRepositoryProtocol[Ticket], Protocol):
    """Repository contract for maintenance ticket persistence operations."""

    def list_filtered(
        self,
        *,
        equipment_id: int | None = None,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Ticket]:
        """List tickets with optional equipment, status, and priority filters."""
        ...

    def apply_updates(self, entity: Ticket, payload: BaseModel) -> Ticket:
        """Apply partial updates to a ticket entity."""
        ...


class TicketRepository(SQLAlchemyRepository[Ticket]):
    """SQLAlchemy implementation of TicketRepositoryProtocol."""

    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Ticket)

    def list_filtered(
        self,
        *,
        equipment_id: int | None = None,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Ticket]:
        """List tickets with optional equipment, status, and priority filters."""
        stmt = select(Ticket)
        if equipment_id is not None:
            stmt = stmt.where(Ticket.equipment_id == equipment_id)
        if status is not None:
            stmt = stmt.where(Ticket.status == status)
        if priority is not None:
            stmt = stmt.where(Ticket.priority == priority)
        stmt = stmt.order_by(Ticket.id.desc()).offset(offset).limit(limit)
        return self._db.scalars(stmt).all()
