from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpdesk_api.core.database import Base

if TYPE_CHECKING:
    from helpdesk_api.models.equipment import Equipment


class TicketStatus(StrEnum):
    """Lifecycle states of a maintenance ticket."""

    ABIERTO = "ABIERTO"
    EN_PROGRESO = "EN_PROGRESO"
    ESPERANDO_REPUESTO = "ESPERANDO_REPUESTO"
    RESUELTO = "RESUELTO"
    CERRADO = "CERRADO"


class TicketPriority(StrEnum):
    """Urgency levels for maintenance tickets."""

    BAJA = "BAJA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"
    CRITICA = "CRITICA"


class Ticket(Base):
    """Represents a help desk / maintenance service order."""

    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    equipment_id: Mapped[int] = mapped_column(
        ForeignKey("equipments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, name="ticket_status_enum"),
        default=TicketStatus.ABIERTO,
        nullable=False,
        index=True,
    )
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority, name="ticket_priority_enum"),
        default=TicketPriority.MEDIA,
        nullable=False,
        index=True,
    )
    assigned_technician: Mapped[str | None] = mapped_column(String(120), nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    equipment: Mapped["Equipment"] = relationship(back_populates="tickets")
