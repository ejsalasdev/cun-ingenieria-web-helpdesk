from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from helpdesk_api.core.database import Base

if TYPE_CHECKING:
    from helpdesk_api.models.equipment import Equipment


class ClientType(StrEnum):
    """Supported client classifications."""

    PERSONA = "PERSONA"
    EMPRESA = "EMPRESA"


class Client(Base):
    """Represents a customer requesting maintenance or help desk services."""

    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(30), nullable=False)
    client_type: Mapped[ClientType] = mapped_column(
        Enum(ClientType, name="client_type_enum"),
        default=ClientType.PERSONA,
        nullable=False,
    )
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    equipments: Mapped[list["Equipment"]] = relationship(
        back_populates="client",
        cascade="all, delete-orphan",
    )
