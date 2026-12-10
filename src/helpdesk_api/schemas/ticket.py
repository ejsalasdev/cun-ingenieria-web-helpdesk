from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from helpdesk_api.models.ticket import TicketPriority, TicketStatus


class TicketBase(BaseModel):
    """Shared maintenance ticket attributes."""

    equipment_id: int = Field(..., gt=0, examples=[1])
    title: str = Field(
        ...,
        min_length=4,
        max_length=150,
        examples=["Atasco constante de papel y rayas al imprimir"],
    )
    description: str = Field(
        ...,
        min_length=5,
        examples=["La impresora toma varias hojas a la vez y el cabezal negro está obstruido."],
    )
    priority: TicketPriority = Field(default=TicketPriority.MEDIA)
    assigned_technician: str | None = Field(default=None, max_length=120, examples=["Carlos Ruiz"])
    diagnosis: str | None = Field(default=None)
    estimated_cost: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)


class TicketCreate(TicketBase):
    """Payload to open a new maintenance ticket."""


class TicketUpdate(BaseModel):
    """Payload to partially update a maintenance ticket."""

    equipment_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=4, max_length=150)
    description: str | None = Field(default=None, min_length=5)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_technician: str | None = Field(default=None, max_length=120)
    diagnosis: str | None = None
    estimated_cost: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)


class TicketResponse(TicketBase):
    """Maintenance ticket representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: TicketStatus
    created_at: datetime
    updated_at: datetime
