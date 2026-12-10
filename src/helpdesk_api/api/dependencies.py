from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from helpdesk_api.core.database import get_db
from helpdesk_api.repositories.client import ClientRepository
from helpdesk_api.repositories.equipment import EquipmentRepository
from helpdesk_api.repositories.ticket import TicketRepository
from helpdesk_api.services.client import ClientService
from helpdesk_api.services.equipment import EquipmentService
from helpdesk_api.services.ticket import TicketService

DbSession = Annotated[Session, Depends(get_db)]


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


ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]
EquipmentServiceDep = Annotated[EquipmentService, Depends(get_equipment_service)]
TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
