"""Testes da triagem de solicitações: PATCH /investigation-requests/{id}/status (RF09 / UC09)."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.domain.models import User
from app.domain.roles import Role
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)
from app.interface.api.routers.investigation_requests import (
    get_investigation_request_repository,
)
from app.main import app


def make_user(role: Role) -> User:
    return User(
        id=1,
        name="Usuario de teste",
        email="teste@investicore.dev",
        hashed_password="x",
        role=role,
    )


@pytest.fixture
def client() -> TestClient:
    """Cliente com repositório em memória e login simulado como analista."""

    repository = InMemoryInvestigationRequestRepository()
    app.dependency_overrides[get_investigation_request_repository] = lambda: repository
    app.dependency_overrides[get_current_user] = lambda: make_user(
        Role.BACKOFFICE_ANALYST
    )
    yield TestClient(app)
    app.dependency_overrides.clear()


def create_request(client: TestClient) -> str:
    response = client.post(
        "/investigation-requests",
        json={"case_description": "Caso de teste.", "client_name": "Maria"},
    )
    return response.json()["id"]


def test_accept_request(client: TestClient):
    request_id = create_request(client)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "accepted"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "accepted"
    assert body["decided_at"] is not None
    assert body["rejection_reason"] is None


def test_reject_request_with_reason(client: TestClient):
    request_id = create_request(client)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "rejected", "reason": "Fora do escopo."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "rejected"
    assert body["rejection_reason"] == "Fora do escopo."


def test_head_of_investigation_can_decide(client: TestClient):
    app.dependency_overrides[get_current_user] = lambda: make_user(
        Role.HEAD_OF_INVESTIGATION
    )
    request_id = create_request(client)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "accepted"},
    )

    assert response.status_code == 200


def test_deciding_twice_returns_409(client: TestClient):
    request_id = create_request(client)
    url = f"/investigation-requests/{request_id}/status"
    client.patch(url, json={"decision": "accepted"})

    response = client.patch(url, json={"decision": "rejected"})

    assert response.status_code == 409


def test_unknown_request_returns_404(client: TestClient):
    response = client.patch(
        f"/investigation-requests/{uuid4()}/status",
        json={"decision": "accepted"},
    )

    assert response.status_code == 404


def test_invalid_decision_returns_422(client: TestClient):
    request_id = create_request(client)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "talvez"},
    )

    assert response.status_code == 422


def test_too_long_reason_returns_400(client: TestClient):
    request_id = create_request(client)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "rejected", "reason": "x" * 501},
    )

    assert response.status_code == 400


def test_client_role_is_forbidden(client: TestClient):
    request_id = create_request(client)
    app.dependency_overrides[get_current_user] = lambda: make_user(Role.CLIENT)

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "accepted"},
    )

    assert response.status_code == 403


def test_request_without_login_is_unauthorized(client: TestClient):
    request_id = create_request(client)
    del app.dependency_overrides[get_current_user]

    response = client.patch(
        f"/investigation-requests/{request_id}/status",
        json={"decision": "accepted"},
    )

    assert response.status_code == 401