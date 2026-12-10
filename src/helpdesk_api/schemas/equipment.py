from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from helpdesk_api.models.equipment import EquipmentCategory


class EquipmentBase(BaseModel):
    """Shared equipment attributes."""

    client_id: int = Field(..., gt=0, examples=[1])
    category: EquipmentCategory = Field(..., examples=[EquipmentCategory.IMPRESORA])
    brand: str = Field(..., min_length=1, max_length=80, examples=["Epson"])
    model: str = Field(..., min_length=1, max_length=100, examples=["EcoTank L3250"])
    serial_number: str = Field(..., min_length=3, max_length=100, examples=["EPS-L3250-99812"])
    notes: str | None = Field(default=None, max_length=500, examples=["Incluye cable USB"])


class EquipmentCreate(EquipmentBase):
    """Payload to register a new piece of equipment."""


class EquipmentUpdate(BaseModel):
    """Payload to partially update an existing equipment record."""

    client_id: int | None = Field(default=None, gt=0)
    category: EquipmentCategory | None = None
    brand: str | None = Field(default=None, min_length=1, max_length=80)
    model: str | None = Field(default=None, min_length=1, max_length=100)
    serial_number: str | None = Field(default=None, min_length=3, max_length=100)
    notes: str | None = Field(default=None, max_length=500)


class EquipmentResponse(EquipmentBase):
    """Equipment representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
