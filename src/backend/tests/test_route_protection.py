"""Integration tests for role-based protection of the API routes (RBAC)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import AccessDeniedLogModel, UserModel
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)
from app.main import app
from app.presentation.api.v1.investigation_requests import (
    get_investigation_request_repository,
)

PASSWORD = "123456"
ENTITY_ID = 1
DOSSIER_ID = "00000000-0000-0000-0000-000000000000"
HASHED_PASSWORD = hash_password(PASSWORD)

PROTECTED_ROUTES = [
    ("get", "/api/v1/dossiers", Role.CLIENT),
    ("get", f"/api/v1/dossiers/{DOSSIER_ID}", Role.CLIENT),
    ("post", "/api/v1/dossiers", Role.INVESTIGATOR),
    ("post", f"/api/v1/dossiers/{DOSSIER_ID}/entities", Role.INVESTIGATOR),
    ("get", "/api/v1/investigated-entities", Role.CLIENT),
    ("post", "/api/v1/investigated-entities", Role.CLIENT),
    ("put", f"/api/v1/investigated-entities/{ENTITY_ID}", Role.CLIENT),
    ("get", "/api/v1/investigation-requests", Role.CLIENT),
    ("get", "/api/v1/task-assignments", Role.INVESTIGATOR),
    ("get", f"/api/v1/task-assignments/{DOSSIER_ID}", Role.INVESTIGATOR),
    ("post", "/api/v1/task-assignments", Role.INVESTIGATOR),
    ("get", "/api/v1/invoices/?client_id=1", Role.INVESTIGATOR),
    ("get", "/api/v1/invoices/101?client_id=1", Role.INVESTIGATOR),
    ("post", "/api/v1/tasks/", Role.CLIENT),
    ("get", "/api/v1/tasks/?investigator_id=1", Role.CLIENT),
    ("get", "/api/v1/tasks/activities/my?investigator_id=1", Role.CLIENT),
    ("get", "/api/v1/tasks/1/activities", Role.CLIENT),
    ("post", "/api/v1/tasks/1/activities?investigator_id=1", Role.CLIENT),
]


@pytest.fixture(name="db")
def db_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with testing_session() as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(db: Session):
    for role in Role:
        db.add(
            UserModel(
                name=role.value,
                email=f"{role.name.lower()}@investicore.dev",
                hashed_password=HASHED_PASSWORD,
                role=role,
            )
        )
    db.commit()
    repository = InMemoryInvestigationRequestRepository()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_investigation_request_repository] = lambda: repository
    yield TestClient(app)
    app.dependency_overrides.clear()


def _auth_header(client: TestClient, role: Role) -> dict:
    response = client.post(
        "/auth/login",
        json={"email": f"{role.name.lower()}@investicore.dev", "password": PASSWORD},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.mark.parametrize("method, path, forbidden_role", PROTECTED_ROUTES)
def test_route_without_token_returns_401(client: TestClient, method, path, forbidden_role):
    response = client.request(method, path, json={})

    assert response.status_code == 401


@pytest.mark.parametrize("method, path, forbidden_role", PROTECTED_ROUTES)
def test_route_with_wrong_role_returns_403_and_is_logged(
    client: TestClient, db: Session, method, path, forbidden_role
):
    headers = _auth_header(client, forbidden_role)

    response = client.request(method, path, json={}, headers=headers)

    assert response.status_code == 403
    logged = db.execute(select(func.count()).select_from(AccessDeniedLogModel)).scalar_one()
    assert logged == 1


def test_investigation_request_submission_stays_public(client: TestClient):
    response = client.post(
        "/api/v1/investigation-requests",
        json={"case_description": "Caso de teste.", "consent_given": True},
    )

    assert response.status_code == 201
