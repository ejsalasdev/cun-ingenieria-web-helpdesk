from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_api.models.user import User
from helpdesk_api.repositories.base import CrudRepositoryProtocol, SQLAlchemyRepository


class UserRepositoryProtocol(CrudRepositoryProtocol[User], Protocol):
    """Repository contract for user authentication persistence."""

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by unique email address."""
        ...


class UserRepository(SQLAlchemyRepository[User]):
    """SQLAlchemy implementation of UserRepositoryProtocol."""

    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=User)

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by unique email address."""
        stmt = select(User).where(User.email == email)
        return self._db.scalar(stmt)
