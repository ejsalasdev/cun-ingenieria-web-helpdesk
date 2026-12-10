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


def _auth_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": password},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_check_is_public(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_protected_endpoints_require_authentication(client: TestClient) -> None:
    assert client.get("/api/v1/clients").status_code == 401
    assert client.get("/api/v1/equipments").status_code == 401
    assert client.get("/api/v1/tickets").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401


def test_login_invalid_credentials_returns_401(client: TestClient) -> None:
    res = client.post(
        "/api/v1/auth/login",
        data={"username": "edgar.salas@cun.edu.co", "password": "wrong-password"},
    )
    assert res.status_code == 401
    assert res.json()["error_code"] == "AUTHENTICATION_FAILED"


def test_rbac_technician_cannot_delete(client: TestClient) -> None:
    tech_headers = _auth_headers(client, "john.mateusc@cun.edu.co", "Temporal2026!")
    assert client.get("/api/v1/clients", headers=tech_headers).status_code == 200

    del_res = client.delete("/api/v1/clients/1", headers=tech_headers)
    assert del_res.status_code == 403
    assert del_res.json()["error_code"] == "FORBIDDEN_ACTION"


def test_change_temporary_password(client: TestClient) -> None:
    tech_headers = _auth_headers(client, "sebastian.mesag@cun.edu.co", "Temporal2026!")
    me_res = client.get("/api/v1/auth/me", headers=tech_headers)
    assert me_res.status_code == 200
    assert me_res.json()["must_change_password"] is True

    change_res = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "Temporal2026!", "new_password": "NuevaClave2026!"},
        headers=tech_headers,
    )
    assert change_res.status_code == 200
    assert change_res.json()["must_change_password"] is False

    new_headers = _auth_headers(client, "sebastian.mesag@cun.edu.co", "NuevaClave2026!")
    assert client.get("/api/v1/auth/me", headers=new_headers).status_code == 200


def test_seed_data_loaded_for_admin(client: TestClient) -> None:
    admin_headers = _auth_headers(client, "edgar.salas@cun.edu.co", "Admin123!")
    assert len(client.get("/api/v1/clients", headers=admin_headers).json()) == 3
    assert len(client.get("/api/v1/equipments", headers=admin_headers).json()) == 5
    assert len(client.get("/api/v1/tickets", headers=admin_headers).json()) == 5


def test_client_crud_duplicate_email_and_not_found(client: TestClient) -> None:
    admin_headers = _auth_headers(client, "edgar.salas@cun.edu.co", "Admin123!")
    payload = {
        "name": "Empresa Demo S.A.S.",
        "email": "contacto@empresademo.co",
        "phone": "+57 315 000 1122",
        "client_type": "EMPRESA",
        "address": "Calle 100 # 20-30",
    }
    create_res = client.post("/api/v1/clients", json=payload, headers=admin_headers)
    assert create_res.status_code == 201
    created = create_res.json()

    dup_res = client.post("/api/v1/clients", json=payload, headers=admin_headers)
    assert dup_res.status_code == 409
    assert dup_res.json()["error_code"] == "DUPLICATE_ENTITY"

    patch_res = client.patch(
        f"/api/v1/clients/{created['id']}",
        json={"phone": "+57 315 999 0000"},
        headers=admin_headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["phone"] == "+57 315 999 0000"

    assert (
        client.delete(f"/api/v1/clients/{created['id']}", headers=admin_headers).status_code == 204
    )
    assert client.get(f"/api/v1/clients/{created['id']}", headers=admin_headers).status_code == 404


def test_ticket_lifecycle_and_invalid_transition(client: TestClient) -> None:
    admin_headers = _auth_headers(client, "edgar.salas@cun.edu.co", "Admin123!")
    create_res = client.post(
        "/api/v1/tickets",
        json={
            "equipment_id": 1,
            "title": "Falla en fuente de poder",
            "description": "No enciende el equipo al presionar el botón.",
            "priority": "ALTA",
        },
        headers=admin_headers,
    )
    assert create_res.status_code == 201
    ticket_id = create_res.json()["id"]

    close_res = client.patch(
        f"/api/v1/tickets/{ticket_id}",
        json={"status": "CERRADO"},
        headers=admin_headers,
    )
    assert close_res.status_code == 200

    invalid_res = client.patch(
        f"/api/v1/tickets/{ticket_id}",
        json={"status": "ABIERTO"},
        headers=admin_headers,
    )
    assert invalid_res.status_code == 422
    assert invalid_res.json()["error_code"] == "BUSINESS_RULE_VIOLATION"
