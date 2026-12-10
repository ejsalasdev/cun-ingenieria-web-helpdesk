from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session


class CrudRepositoryProtocol[ModelT](Protocol):
    """Generic CRUD repository interface for dependency inversion."""

    def get_by_id(self, entity_id: int) -> ModelT | None:
        """Fetch an entity by its primary key."""
        ...

    def list_all(self, *, offset: int = 0, limit: int = 100) -> Sequence[ModelT]:
        """Return a paginated list of entities."""
        ...

    def save(self, entity: ModelT) -> ModelT:
        """Persist a new or modified entity."""
        ...

    def delete(self, entity: ModelT) -> None:
        """Delete an entity from persistence."""
        ...


class SQLAlchemyRepository[ModelT]:
    """Reusable SQLAlchemy 2.0 base repository implementing common CRUD operations."""

    def __init__(self, db: Session, model: type[ModelT]) -> None:
        self._db = db
        self._model = model

    def get_by_id(self, entity_id: int) -> ModelT | None:
        """Fetch an entity by its primary key."""
        return self._db.get(self._model, entity_id)

    def list_all(self, *, offset: int = 0, limit: int = 100) -> Sequence[ModelT]:
        """Return a paginated list of entities ordered by primary key."""
        stmt = select(self._model).offset(offset).limit(limit)
        return self._db.scalars(stmt).all()

    def save(self, entity: ModelT) -> ModelT:
        """Add, commit, and refresh an entity in the database."""
        self._db.add(entity)
        self._db.commit()
        self._db.refresh(entity)
        return entity

    def apply_updates(self, entity: ModelT, payload: BaseModel) -> ModelT:
        """Apply partial updates from a Pydantic model and persist changes."""
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(entity, field, value)
        return self.save(entity)

    def delete(self, entity: ModelT) -> None:
        """Remove an entity from the database."""
        self._db.delete(entity)
        self._db.commit()
