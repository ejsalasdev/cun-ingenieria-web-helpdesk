from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import Session, sessionmaker

from helpdesk_api.core.database import Base, get_db
from helpdesk_api.db.seed import seed_database
from helpdesk_api.main import create_app


@pytest.fixture()
def client() -> Generator[TestClient]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    with testing_session() as db:
        seed_database(db)

    def override_get_db() -> Generator[Session]:
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app = create_app(enable_lifespan=False)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def test_health_check(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_seed_data_loaded(client: TestClient) -> None:
    clients_res = client.get("/api/v1/clients")
    equipments_res = client.get("/api/v1/equipments")
    tickets_res = client.get("/api/v1/tickets")

    assert clients_res.status_code == 200
    assert len(clients_res.json()) == 3
    assert len(equipments_res.json()) == 5
    assert len(tickets_res.json()) == 5


def test_client_crud_and_duplicate_email(client: TestClient) -> None:
    payload = {
        "name": "Empresa Demo S.A.S.",
        "email": "contacto@empresademo.co",
        "phone": "+57 315 000 1122",
        "client_type": "EMPRESA",
        "address": "Calle 100 # 20-30",
    }
    create_res = client.post("/api/v1/clients", json=payload)
    assert create_res.status_code == 201
    created = create_res.json()

    dup_res = client.post("/api/v1/clients", json=payload)
    assert dup_res.status_code == 409
    assert dup_res.json()["error_code"] == "DUPLICATE_ENTITY"

    patch_res = client.patch(f"/api/v1/clients/{created['id']}", json={"phone": "+57 315 999 0000"})
    assert patch_res.status_code == 200
    assert patch_res.json()["phone"] == "+57 315 999 0000"

    del_res = client.delete(f"/api/v1/clients/{created['id']}")
    assert del_res.status_code == 204


def test_ticket_lifecycle_and_invalid_transition(client: TestClient) -> None:
    create_res = client.post(
        "/api/v1/tickets",
        json={
            "equipment_id": 1,
            "title": "Falla en fuente de poder",
            "description": "No enciende el equipo al presionar el botón.",
            "priority": "ALTA",
        },
    )
    assert create_res.status_code == 201
    ticket_id = create_res.json()["id"]

    close_res = client.patch(f"/api/v1/tickets/{ticket_id}", json={"status": "CERRADO"})
    assert close_res.status_code == 200

    invalid_res = client.patch(f"/api/v1/tickets/{ticket_id}", json={"status": "ABIERTO"})
    assert invalid_res.status_code == 422
    assert invalid_res.json()["error_code"] == "BUSINESS_RULE_VIOLATION"
