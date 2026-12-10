from collections.abc import Sequence

from helpdesk_api.core.exceptions import DuplicateEntityError, EntityNotFoundError
from helpdesk_api.models.equipment import Equipment, EquipmentCategory
from helpdesk_api.repositories.client import ClientRepositoryProtocol
from helpdesk_api.repositories.equipment import EquipmentRepositoryProtocol
from helpdesk_api.schemas.equipment import EquipmentCreate, EquipmentUpdate


class EquipmentService:
    """Application service for managing customer hardware equipment."""

    def __init__(
        self,
        equipment_repo: EquipmentRepositoryProtocol,
        client_repo: ClientRepositoryProtocol,
    ) -> None:
        self._equipment_repo = equipment_repo
        self._client_repo = client_repo

    def list_equipments(
        self,
        *,
        client_id: int | None = None,
        category: EquipmentCategory | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> Sequence[Equipment]:
        """Return equipment filtered optionally by client or category."""
        return self._equipment_repo.list_filtered(
            client_id=client_id,
            category=category,
            offset=offset,
            limit=limit,
        )

    def get_equipment(self, equipment_id: int) -> Equipment:
        """Retrieve equipment by ID or raise EntityNotFoundError."""
        equipment = self._equipment_repo.get_by_id(equipment_id)
        if equipment is None:
            raise EntityNotFoundError("Equipment", equipment_id)
        return equipment

    def create_equipment(self, payload: EquipmentCreate) -> Equipment:
        """Register new equipment after validating owner client and serial uniqueness."""
        self._ensure_client_exists(payload.client_id)
        self._ensure_serial_unique(payload.serial_number)
        equipment = Equipment(**payload.model_dump())
        return self._equipment_repo.save(equipment)

    def update_equipment(self, equipment_id: int, payload: EquipmentUpdate) -> Equipment:
        """Update equipment details while validating foreign keys and serial uniqueness."""
        equipment = self.get_equipment(equipment_id)
        if payload.client_id is not None and payload.client_id != equipment.client_id:
            self._ensure_client_exists(payload.client_id)
        if payload.serial_number is not None and payload.serial_number != equipment.serial_number:
            self._ensure_serial_unique(payload.serial_number)
        return self._equipment_repo.apply_updates(equipment, payload)

    def delete_equipment(self, equipment_id: int) -> None:
        """Delete an equipment record."""
        equipment = self.get_equipment(equipment_id)
        self._equipment_repo.delete(equipment)

    def _ensure_client_exists(self, client_id: int) -> None:
        if self._client_repo.get_by_id(client_id) is None:
            raise EntityNotFoundError("Client", client_id)

    def _ensure_serial_unique(self, serial_number: str) -> None:
        if self._equipment_repo.get_by_serial(serial_number) is not None:
            raise DuplicateEntityError("Equipment", "serial_number", serial_number)
