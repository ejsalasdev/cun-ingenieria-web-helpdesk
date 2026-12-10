from helpdesk_api.repositories.client import ClientRepository, ClientRepositoryProtocol
from helpdesk_api.repositories.equipment import (
    EquipmentRepository,
    EquipmentRepositoryProtocol,
)
from helpdesk_api.repositories.ticket import TicketRepository, TicketRepositoryProtocol

__all__ = [
    "ClientRepository",
    "ClientRepositoryProtocol",
    "EquipmentRepository",
    "EquipmentRepositoryProtocol",
    "TicketRepository",
    "TicketRepositoryProtocol",
]
