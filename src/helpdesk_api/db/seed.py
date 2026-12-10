from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from helpdesk_api.core.security import hash_password
from helpdesk_api.models.client import Client, ClientType
from helpdesk_api.models.equipment import Equipment, EquipmentCategory
from helpdesk_api.models.ticket import Ticket, TicketPriority, TicketStatus
from helpdesk_api.models.user import User, UserRole


def seed_database(db: Session) -> bool:
    """Populate initial test data and default operators if missing.

    Returns:
        True if any seed data was inserted, False if already populated.
    """
    users_seeded = _seed_users(db)
    has_clients = db.scalar(select(Client.id).limit(1)) is not None
    if has_clients:
        return users_seeded

    clients = _build_seed_clients()
    db.add_all(clients)
    db.flush()

    equipments = _build_seed_equipments(clients)
    db.add_all(equipments)
    db.flush()

    tickets = _build_seed_tickets(equipments)
    db.add_all(tickets)
    db.commit()
    return True


def _seed_users(db: Session) -> bool:
    team_users = [
        User(
            full_name="Edgar Salas",
            email="edgar.salas@cun.edu.co",
            hashed_password=hash_password("Admin123!"),
            role=UserRole.ADMIN,
            must_change_password=False,
        ),
        User(
            full_name="John Mateus",
            email="john.mateusc@cun.edu.co",
            hashed_password=hash_password("Temporal2026!"),
            role=UserRole.TECNICO,
            must_change_password=True,
        ),
        User(
            full_name="Sebastian Mesa",
            email="sebastian.mesag@cun.edu.co",
            hashed_password=hash_password("Temporal2026!"),
            role=UserRole.TECNICO,
            must_change_password=True,
        ),
    ]
    inserted = False
    for candidate in team_users:
        exists = db.scalar(select(User.id).where(User.email == candidate.email))
        if exists is None:
            db.add(candidate)
            inserted = True
    if inserted:
        db.commit()
    return inserted


def _build_seed_clients() -> list[Client]:
    return [
        Client(
            name="Clínica Odontológica Sonrisa S.A.S.",
            email="soporte@clinicasonrisa.co",
            phone="+57 310 452 8890",
            client_type=ClientType.EMPRESA,
            address="Calle 93 # 14-20, Bogotá",
        ),
        Client(
            name="Laura Camila Mendoza",
            email="laura.mendoza@correo.co",
            phone="+57 320 918 3341",
            client_type=ClientType.PERSONA,
            address="Cra 45 # 52-18, Medellín",
        ),
        Client(
            name="Contadores Asociados del Norte",
            email="ti@contadoresnorte.co",
            phone="+57 301 774 1122",
            client_type=ClientType.EMPRESA,
            address="Av. 19 # 118-30, Bogotá",
        ),
    ]


def _build_seed_equipments(clients: list[Client]) -> list[Equipment]:
    return [
        Equipment(
            client_id=clients[0].id,
            category=EquipmentCategory.IMPRESORA,
            brand="Epson",
            model="EcoTank L3250",
            serial_number="EPS-L3250-001",
            notes="Impresora de recepción con sistema de tinta continua.",
        ),
        Equipment(
            client_id=clients[0].id,
            category=EquipmentCategory.COMPUTADOR,
            brand="Dell",
            model="OptiPlex 7090",
            serial_number="DELL-OPT-7090-A1",
            notes="Equipo principal de facturación.",
        ),
        Equipment(
            client_id=clients[1].id,
            category=EquipmentCategory.PORTATIL,
            brand="Lenovo",
            model="ThinkPad T14 Gen 3",
            serial_number="LEN-T14-88421",
            notes="Incluye cargador original USB-C.",
        ),
        Equipment(
            client_id=clients[2].id,
            category=EquipmentCategory.IMPRESORA,
            brand="HP",
            model="LaserJet Pro M404dn",
            serial_number="HP-LJ404-55910",
            notes="Impresora láser monocromática de red.",
        ),
        Equipment(
            client_id=clients[2].id,
            category=EquipmentCategory.COMPUTADOR,
            brand="HP",
            model="ProDesk 400 G7",
            serial_number="HP-PD400-33219",
            notes="Estación de trabajo contable.",
        ),
    ]


def _build_seed_tickets(equipments: list[Equipment]) -> list[Ticket]:
    return [
        Ticket(
            equipment_id=equipments[0].id,
            title="Cabezal obstruido y atasco de papel",
            description="La impresora imprime con líneas blancas y toma varias hojas juntas.",
            status=TicketStatus.EN_PROGRESO,
            priority=TicketPriority.ALTA,
            assigned_technician="John Mateus",
            diagnosis="Rodillo de arrastre desgastado y cabezal con aire en manguera.",
            estimated_cost=Decimal("120000.00"),
        ),
        Ticket(
            equipment_id=equipments[1].id,
            title="Sobrecalentamiento y lentitud extrema",
            description="El equipo se apaga después de 30 minutos de uso continuo.",
            status=TicketStatus.ABIERTO,
            priority=TicketPriority.CRITICA,
            assigned_technician="Sebastian Mesa",
            diagnosis=None,
            estimated_cost=Decimal("95000.00"),
        ),
        Ticket(
            equipment_id=equipments[2].id,
            title="Mantenimiento preventivo y cambio de pasta térmica",
            description="Limpieza interna de ventilador y optimización de sistema operativo.",
            status=TicketStatus.RESUELTO,
            priority=TicketPriority.BAJA,
            assigned_technician="John Mateus",
            diagnosis="Acumulación de polvo en disipador; pasta térmica reemplazada.",
            estimated_cost=Decimal("85000.00"),
        ),
        Ticket(
            equipment_id=equipments[3].id,
            title="Error de fusor al encender",
            description="Muestra código 50.2 Fuser Error en pantalla LCD.",
            status=TicketStatus.ESPERANDO_REPUESTO,
            priority=TicketPriority.ALTA,
            assigned_technician="Sebastian Mesa",
            diagnosis="Película de fusor rota; se solicitó repuesto al proveedor.",
            estimated_cost=Decimal("240000.00"),
        ),
        Ticket(
            equipment_id=equipments[4].id,
            title="Actualización de SSD y memoria RAM",
            description="Instalación de SSD NVMe de 1TB y clonación de sistema.",
            status=TicketStatus.CERRADO,
            priority=TicketPriority.MEDIA,
            assigned_technician="Edgar Salas",
            diagnosis="SSD instalado y sistema migrado sin pérdida de datos.",
            estimated_cost=Decimal("310000.00"),
        ),
    ]
