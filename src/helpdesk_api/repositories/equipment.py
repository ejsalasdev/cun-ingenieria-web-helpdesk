from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_api.models.equipment import Equipment, EquipmentCategory
from helpdesk_api.repositories.base import CrudRepositoryProtocol, SQLAlchemyRepository


class EquipmentRepositoryProtocol(CrudRepositoryProtocol[Equipment], Protocol):
    """Repository contract for equipment persistence operations."""

    def get_by_serial(self, serial_number: str) -> Equipment | None:
        """Fetch equipment by unique serial number."""
        ...

    def list_filtered(
        self,
        *,
        client_id: int | None = None,
        category: EquipmentCategory | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Equipment]:
        """List equipment optionally filtered by client or category."""
        ...

    def apply_updates(self, entity: Equipment, payload: BaseModel) -> Equipment:
        """Apply partial updates to an equipment entity."""
        ...


class EquipmentRepository(SQLAlchemyRepository[Equipment]):
    """SQLAlchemy implementation of EquipmentRepositoryProtocol."""

    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Equipment)

    def get_by_serial(self, serial_number: str) -> Equipment | None:
        """Fetch equipment by unique serial number."""
        stmt = select(Equipment).where(Equipment.serial_number == serial_number)
        return self._db.scalar(stmt)

    def list_filtered(
        self,
        *,
        client_id: int | None = None,
        category: EquipmentCategory | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Equipment]:
        """List equipment optionally filtered by client or category."""
        stmt = select(Equipment)
        if client_id is not None:
            stmt = stmt.where(Equipment.client_id == client_id)
        if category is not None:
            stmt = stmt.where(Equipment.category == category)
        stmt = stmt.order_by(Equipment.id).offset(offset).limit(limit)
        return self._db.scalars(stmt).all()
