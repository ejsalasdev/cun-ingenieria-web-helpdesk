from collections.abc import Sequence

from helpdesk_api.core.exceptions import DuplicateEntityError, EntityNotFoundError
from helpdesk_api.models.client import Client
from helpdesk_api.repositories.client import ClientRepositoryProtocol
from helpdesk_api.schemas.client import ClientCreate, ClientUpdate


class ClientService:
    """Application service for managing help desk clients."""

    def __init__(self, repository: ClientRepositoryProtocol) -> None:
        self._repository = repository

    def list_clients(self, *, offset: int = 0, limit: int = 100) -> Sequence[Client]:
        """Return paginated clients."""
        return self._repository.list_all(offset=offset, limit=limit)

    def get_client(self, client_id: int) -> Client:
        """Retrieve a client by ID or raise EntityNotFoundError."""
        client = self._repository.get_by_id(client_id)
        if client is None:
            raise EntityNotFoundError("Client", client_id)
        return client

    def create_client(self, payload: ClientCreate) -> Client:
        """Register a new client after verifying email uniqueness."""
        if self._repository.get_by_email(payload.email) is not None:
            raise DuplicateEntityError("Client", "email", payload.email)
        client = Client(**payload.model_dump())
        return self._repository.save(client)

    def update_client(self, client_id: int, payload: ClientUpdate) -> Client:
        """Update an existing client while preserving email uniqueness."""
        client = self.get_client(client_id)
        if payload.email is not None and payload.email != client.email:
            existing = self._repository.get_by_email(payload.email)
            if existing is not None:
                raise DuplicateEntityError("Client", "email", payload.email)
        return self._repository.apply_updates(client, payload)

    def delete_client(self, client_id: int) -> None:
        """Delete a client and cascade to their equipment and tickets."""
        client = self.get_client(client_id)
        self._repository.delete(client)
