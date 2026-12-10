from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpdesk_api.core.database import Base

if TYPE_CHECKING:
    from helpdesk_api.models.client import Client
    from helpdesk_api.models.ticket import Ticket


class EquipmentCategory(StrEnum):
    """Categories of hardware devices serviced by the company."""

    COMPUTADOR = "COMPUTADOR"
    PORTATIL = "PORTATIL"
    IMPRESORA = "IMPRESORA"
    RED = "RED"
    OTRO = "OTRO"


class Equipment(Base):
    """Represents a hardware asset registered for maintenance."""

    __tablename__ = "equipments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category: Mapped[EquipmentCategory] = mapped_column(
        Enum(EquipmentCategory, name="equipment_category_enum"),
        nullable=False,
    )
    brand: Mapped[str] = mapped_column(String(80), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    serial_number: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    client: Mapped["Client"] = relationship(back_populates="equipments")
    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="equipment",
        cascade="all, delete-orphan",
    )
