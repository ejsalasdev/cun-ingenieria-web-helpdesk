from typing import Annotated

from fastapi import APIRouter, Query, status

from helpdesk_api.api.dependencies import ClientServiceDep
from helpdesk_api.models.client import Client
from helpdesk_api.schemas.client import ClientCreate, ClientResponse, ClientUpdate

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get(
    "",
    response_model=list[ClientResponse],
    summary="Listar clientes",
)
def list_clients(
    service: ClientServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
) -> list[Client]:
    """Return a paginated list of registered clients."""
    return list(service.list_clients(offset=offset, limit=limit))


@router.get(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Obtener cliente por ID",
)
def get_client(client_id: int, service: ClientServiceDep) -> Client:
    """Retrieve a single client by its identifier."""
    return service.get_client(client_id)


@router.post(
    "",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo cliente",
)
def create_client(payload: ClientCreate, service: ClientServiceDep) -> Client:
    """Create a new help desk client."""
    return service.create_client(payload)


@router.patch(
    "/{client_id}",
    response_model=ClientResponse,
    summary="Actualizar cliente parcialmente",
)
def update_client(
    client_id: int,
    payload: ClientUpdate,
    service: ClientServiceDep,
) -> Client:
    """Update an existing client's attributes."""
    return service.update_client(client_id, payload)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar cliente",
)
def delete_client(client_id: int, service: ClientServiceDep) -> None:
    """Delete a client and its associated records."""
    service.delete_client(client_id)
