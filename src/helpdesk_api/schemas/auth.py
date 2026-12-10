from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from helpdesk_api.models.user import UserRole


class UserResponse(BaseModel):
    """Public representation of an authenticated user."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    full_name: str = Field(..., examples=["Edgar Salas"])
    email: EmailStr = Field(..., examples=["edgar.salas@cun.edu.co"])
    role: UserRole = Field(..., examples=[UserRole.ADMIN])
    is_active: bool = Field(..., examples=[True])
    must_change_password: bool = Field(..., examples=[False])
    created_at: datetime


class ChangePasswordRequest(BaseModel):
    """Payload to replace a temporary or current operator password."""

    current_password: str = Field(..., min_length=6, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserCreate(BaseModel):
    """Payload to register a new system operator (Admin only)."""

    full_name: str = Field(..., min_length=2, max_length=120, examples=["Laura Técnico"])
    email: EmailStr = Field(..., examples=["laura.tec@techcare.co"])
    password: str = Field(..., min_length=8, max_length=128, examples=["ClaveSegura123!"])
    role: UserRole = Field(default=UserRole.TECNICO)


class TokenResponse(BaseModel):
    """OAuth2 Bearer token response returned on successful login."""

    access_token: str = Field(..., description="JWT signed Bearer token.")
    token_type: str = Field(default="bearer", examples=["bearer"])
    user: UserResponse
