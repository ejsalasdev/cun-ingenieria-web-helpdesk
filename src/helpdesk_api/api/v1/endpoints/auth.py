from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from helpdesk_api.api.dependencies import AdminUserDep, AuthServiceDep, CurrentUserDep
from helpdesk_api.models.user import User
from helpdesk_api.schemas.auth import (
    ChangePasswordRequest,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from helpdesk_api.schemas.common import ErrorResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesión y obtener JWT Bearer Token",
    description=(
        "Autentica a un operador (`ADMIN` o `TECNICO`) usando `username` (correo) y `password`. "
        "Compatible con el botón **Authorize** de Swagger UI."
    ),
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Credenciales inválidas o usuario inactivo.",
        },
    },
)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
) -> TokenResponse:
    """Authenticate an operator and return a signed JWT Bearer token."""
    return service.authenticate(email=form_data.username, password=form_data.password)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Consultar perfil del usuario autenticado",
    description="Devuelve la información del operador dueño del token JWT actual.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Token faltante, inválido o expirado.",
        },
    },
)
def read_current_user(current_user: CurrentUserDep) -> User:
    """Return the currently authenticated user profile."""
    return current_user


@router.post(
    "/change-password",
    response_model=UserResponse,
    summary="Cambiar contraseña del operador autenticado",
    description=(
        "Permite a un operador cambiar su contraseña temporal o actual por una definitiva."
    ),
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "model": ErrorResponse,
            "description": "Contraseña actual incorrecta o token inválido.",
        },
    },
)
def change_password(
    payload: ChangePasswordRequest,
    current_user: CurrentUserDep,
    service: AuthServiceDep,
) -> User:
    """Update the authenticated operator's password."""
    return service.change_password(
        user=current_user,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )


@router.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo operador (Solo ADMIN)",
    description="Crea una nueva cuenta de operador (`ADMIN` o `TECNICO`). Requiere rol `ADMIN`.",
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_403_FORBIDDEN: {
            "model": ErrorResponse,
            "description": "El usuario autenticado no tiene rol ADMIN.",
        },
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": "Ya existe un usuario registrado con ese correo.",
        },
    },
)
def register_user(
    payload: UserCreate,
    service: AuthServiceDep,
    _admin: AdminUserDep,
) -> User:
    """Register a new operator account (restricted to ADMIN role)."""
    return service.register_user(payload)
