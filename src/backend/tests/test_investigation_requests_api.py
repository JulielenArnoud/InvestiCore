"""Testes de integração da API de Investigation Requests (RF09 / UC09)."""

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.domain.roles import Role

from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)
from app.presentation.api.v1.investigation_requests import (
    get_investigation_request_repository,
)
from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Cliente de teste com um repositório em memória isolado por teste."""

    repository = InMemoryInvestigationRequestRepository()
    app.dependency_overrides[get_investigation_request_repository] = lambda: repository
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        role=Role.BACKOFFICE_ANALYST
    )
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_post_registers_request_and_returns_201(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Suspeita de infidelidade conjugal.", "client_name": "Maria Silva", "consent_given": True},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["case_description"] == "Suspeita de infidelidade conjugal."
    assert body["client_name"] == "Maria Silva"
    assert body["status"] == "pending"
    assert body["id"]
    assert body["created_at"]
    assert body["consent_given"] is True
    assert body["consent_at"]


def test_post_allows_anonymous_request(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Investigar possível fraude.", "consent_given": True},
    )

    assert response.status_code == 201
    assert response.json()["client_name"] is None


def test_post_rejects_missing_case_description(client: TestClient):
    response = client.post("/api/v1/investigation-requests", json={"case_description": "   ", "consent_given": True})

    assert response.status_code == 400


def test_registered_request_is_available_for_back_office_analyst(client: TestClient):
    client.post("/api/v1/investigation-requests", json={"case_description": "Caso de teste.", "consent_given": True})

    response = client.get("/api/v1/investigation-requests")

    assert response.status_code == 200
    descriptions = [item["case_description"] for item in response.json()]
    assert "Caso de teste." in descriptions


def test_post_rejects_request_without_consent(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Caso de teste.", "consent_given": False},
    )

    assert response.status_code == 400
    assert client.get("/api/v1/investigation-requests").json() == []


def test_post_rejects_request_with_missing_consent_field(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Caso de teste."},
    )

    assert response.status_code == 422
    assert client.get("/api/v1/investigation-requests").json() == []
