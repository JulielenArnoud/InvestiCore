"""Testes de integração da API de Investigation Requests (RF09 / UC09)."""

import pytest
from fastapi.testclient import TestClient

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
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_post_registers_request_and_returns_201(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Suspeita de infidelidade conjugal.", "client_name": "Maria Silva"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["case_description"] == "Suspeita de infidelidade conjugal."
    assert body["client_name"] == "Maria Silva"
    assert body["status"] == "pending"
    assert body["id"]
    assert body["created_at"]


def test_post_allows_anonymous_request(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Investigar possível fraude."},
    )

    assert response.status_code == 201
    assert response.json()["client_name"] is None


def test_post_rejects_missing_case_description(client: TestClient):
    response = client.post("/api/v1/investigation-requests", json={"case_description": "   "})

    assert response.status_code == 400


def test_registered_request_is_available_for_back_office_analyst(client: TestClient):
    client.post("/api/v1/investigation-requests", json={"case_description": "Caso de teste."})

    response = client.get("/api/v1/investigation-requests")

    assert response.status_code == 200
    descriptions = [item["case_description"] for item in response.json()]
    assert "Caso de teste." in descriptions