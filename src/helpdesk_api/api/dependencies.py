from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from helpdesk_api.core.database import get_db
from helpdesk_api.core.exceptions import AuthorizationError, InvalidTokenError
from helpdesk_api.core.security import decode_access_token
from helpdesk_api.models.user import User, UserRole
from helpdesk_api.repositories.client import ClientRepository
from helpdesk_api.repositories.equipment import EquipmentRepository
from helpdesk_api.repositories.ticket import TicketRepository
from helpdesk_api.repositories.user import UserRepository
from helpdesk_api.services.auth import AuthService
from helpdesk_api.services.client import ClientService
from helpdesk_api.services.equipment import EquipmentService
from helpdesk_api.services.ticket import TicketService

DbSession = Annotated[Session, Depends(get_db)]

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    description="Autenticación JWT Bearer. Usa /api/v1/auth/login para obtener el token.",
)


def get_auth_service(db: DbSession) -> AuthService:
    """Provide an AuthService wired with its SQLAlchemy user repository."""
    return AuthService(repository=UserRepository(db))


def get_client_service(db: DbSession) -> ClientService:
    """Provide a ClientService wired with its SQLAlchemy repository."""
    return ClientService(repository=ClientRepository(db))


def get_equipment_service(db: DbSession) -> EquipmentService:
    """Provide an EquipmentService wired with required repositories."""
    return EquipmentService(
        equipment_repo=EquipmentRepository(db),
        client_repo=ClientRepository(db),
    )


def get_ticket_service(db: DbSession) -> TicketService:
    """Provide a TicketService wired with required repositories."""
    return TicketService(
        ticket_repo=TicketRepository(db),
        equipment_repo=EquipmentRepository(db),
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]
EquipmentServiceDep = Annotated[EquipmentService, Depends(get_equipment_service)]
TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    auth_service: AuthServiceDep,
) -> User:
    """Extract and validate the authenticated operator from a Bearer JWT."""
    claims = decode_access_token(token)
    try:
        user_id = int(claims["sub"])
    except ValueError as exc:
        raise InvalidTokenError from exc
    return auth_service.get_active_user(user_id)


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_admin(current_user: CurrentUserDep) -> User:
    """Enforce ADMIN role for privileged operations (RBAC)."""
    if current_user.role != UserRole.ADMIN:
        raise AuthorizationError(UserRole.ADMIN.value)
    return current_user


AdminUserDep = Annotated[User, Depends(require_admin)]
