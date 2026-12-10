from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Standardized API error payload."""

    error_code: str = Field(..., examples=["ENTITY_NOT_FOUND"])
    detail: str = Field(..., examples=["Client with identifier '99' was not found."])


class HealthResponse(BaseModel):
    """Health check response for container and cloud orchestrators."""

    status: str = Field(..., examples=["ok"])
    database: str = Field(..., examples=["connected"])
    environment: str = Field(..., examples=["development"])
