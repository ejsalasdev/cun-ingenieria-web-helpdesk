from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from helpdesk_api.models.client import ClientType


class ClientBase(BaseModel):
    """Shared client attributes."""

    name: str = Field(..., min_length=2, max_length=120, examples=["Clínica Dental Norte"])
    email: EmailStr = Field(..., examples=["soporte@clinicadental.co"])
    phone: str = Field(..., min_length=7, max_length=30, examples=["+57 300 456 7890"])
    client_type: ClientType = Field(default=ClientType.PERSONA)
    address: str | None = Field(default=None, max_length=255, examples=["Cra 15 # 88-21, Bogotá"])


class ClientCreate(ClientBase):
    """Payload to register a new client."""


class ClientUpdate(BaseModel):
    """Payload to partially update an existing client."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    client_type: ClientType | None = None
    address: str | None = Field(default=None, max_length=255)


class ClientResponse(ClientBase):
    """Client representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
