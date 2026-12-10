from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from helpdesk_api.api.dependencies import AdminUserDep, ClientServiceDep, CurrentUserDep
from helpdesk_api.models.client import Client
from helpdesk_api.schemas.client import ClientCreate, ClientResponse, ClientUpdate
from helpdesk_api.schemas.common import ErrorResponse

router = APIRouter(prefix="/clients", tags=["Clients"])

_AUTH_RESPONSES: dict[int | str, dict[str, object]] = {
    status.HTTP_401_UNAUTHORIZED: {
        "model": ErrorResponse,
        "description": "Token JWT faltante, inválido o expirado.",
    },
}


@router.get(
    "",
    response_model=list[ClientResponse],
    summary="Listar clientes",
    description="Retorna un listado paginado de clientes (`PERSONA` o `EMPRESA`) registrados.",
    responses=_AUTH_RESPONSES,
)
def list_clients(
    service: ClientServiceDep,
    _user: CurrentUserDep,
    offset: Annotated[int, Query(ge=0, description="Desplazamiento inicial")] = 0,
    limit: Annotated[int, Query(ge=1, le=200, description="Máximo de registros")] = 100,
) -> list[Client]:
    """Return a paginated list of registered clients."""
    return list(service.list_clients(offset=offset, limit=limit))


@router.get(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Obtener cliente por ID",
    description="Consulta el detalle de un cliente específico por su identificador numérico.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "El cliente solicitado no existe.",
        },
    },
)
def get_client(
    client_id: Annotated[int, Path(gt=0, description="ID único del cliente")],
    service: ClientServiceDep,
    _user: CurrentUserDep,
) -> Client:
    """Retrieve a single client by its identifier."""
    return service.get_client(client_id)


@router.post(
    "",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo cliente",
    description="Crea un nuevo cliente validando que su correo electrónico sea único.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": "Ya existe un cliente registrado con ese correo.",
        },
    },
)
def create_client(
    payload: ClientCreate,
    service: ClientServiceDep,
    _user: CurrentUserDep,
) -> Client:
    """Create a new help desk client."""
    return service.create_client(payload)


@router.patch(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Actualizar cliente parcialmente",
    description="Actualiza uno o más campos de un cliente existente preservando unicidad de email.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse},
    },
)
def update_client(
    client_id: Annotated[int, Path(gt=0, description="ID único del cliente")],
    payload: ClientUpdate,
    service: ClientServiceDep,
    _user: CurrentUserDep,
) -> Client:
    """Update an existing client's attributes."""
    return service.update_client(client_id, payload)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar cliente (Solo ADMIN)",
    description="Elimina un cliente y en cascada sus equipos y tickets. Requiere rol `ADMIN`.",
    responses={
        **_AUTH_RESPONSES,
        status.HTTP_403_FORBIDDEN: {
            "model": ErrorResponse,
            "description": "Operación restringida al rol ADMIN.",
        },
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    },
)
def delete_client(
    client_id: Annotated[int, Path(gt=0, description="ID único del cliente")],
    service: ClientServiceDep,
    _admin: AdminUserDep,
) -> None:
    """Delete a client and its associated records (ADMIN only)."""
    service.delete_client(client_id)
