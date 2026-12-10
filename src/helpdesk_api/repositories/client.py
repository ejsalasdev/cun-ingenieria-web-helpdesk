from typing import Protocol

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_api.models.client import Client
from helpdesk_api.repositories.base import CrudRepositoryProtocol, SQLAlchemyRepository


class ClientRepositoryProtocol(CrudRepositoryProtocol[Client], Protocol):
    """Repository contract for client persistence operations."""

    def get_by_email(self, email: str) -> Client | None:
        """Fetch a client by unique email address."""
        ...

    def apply_updates(self, entity: Client, payload: BaseModel) -> Client:
        """Apply partial updates to a client entity."""
        ...


class ClientRepository(SQLAlchemyRepository[Client]):
    """SQLAlchemy implementation of ClientRepositoryProtocol."""

    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Client)

    def get_by_email(self, email: str) -> Client | None:
        """Fetch a client by unique email address."""
        stmt = select(Client).where(Client.email == email)
        return self._db.scalar(stmt)
