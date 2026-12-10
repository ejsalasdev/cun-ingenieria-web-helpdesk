from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from helpdesk_api.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    BusinessRuleError,
    DomainError,
    DuplicateEntityError,
    EntityNotFoundError,
)

STATUS_CODE_BY_ERROR: tuple[tuple[type[DomainError], int], ...] = (
    (AuthenticationError, status.HTTP_401_UNAUTHORIZED),
    (AuthorizationError, status.HTTP_403_FORBIDDEN),
    (EntityNotFoundError, status.HTTP_404_NOT_FOUND),
    (DuplicateEntityError, status.HTTP_409_CONFLICT),
    (BusinessRuleError, status.HTTP_422_UNPROCESSABLE_CONTENT),
)


def _resolve_status_code(exc: DomainError) -> int:
    for error_type, http_status in STATUS_CODE_BY_ERROR:
        if isinstance(exc, error_type):
            return http_status
    return status.HTTP_400_BAD_REQUEST


def register_exception_handlers(app: FastAPI) -> None:
    """Attach domain exception handlers to the FastAPI application."""

    @app.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=_resolve_status_code(exc),
            content={"error_code": exc.error_code, "detail": exc.message},
        )
