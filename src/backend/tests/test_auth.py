import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from app.core.security import hash_password
from app.db import get_session
from app.domain.models import User
from app.domain.roles import Role
from app.main import app


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="head_of_investigation_user")
def head_of_investigation_user_fixture(session: Session):
    user = User(
        name="Carla Chefe",
        email="chefe@investicore.dev",
        hashed_password=hash_password("123456"),
        role=Role.HEAD_OF_INVESTIGATION,
    )
    session.add(user)
    session.commit()
    return user


@pytest.fixture(name="investigator_user")
def investigator_user_fixture(session: Session):
    user = User(
        name="Diego Investigador",
        email="investigador@investicore.dev",
        hashed_password=hash_password("123456"),
        role=Role.INVESTIGATOR,
    )
    session.add(user)
    session.commit()
    return user


def test_login_with_correct_credentials(client: TestClient, head_of_investigation_user):
    response = client.post(
        "/auth/login",
        json={"email": head_of_investigation_user.email, "password": "123456"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["role"] == "Head of Investigation"
    assert "access_token" in body


def test_login_with_wrong_password_fails(client: TestClient, head_of_investigation_user):
    response = client.post(
        "/auth/login",
        json={"email": head_of_investigation_user.email, "password": "errada"},
    )
    assert response.status_code == 401


def test_correct_role_can_access_protected_route(
    client: TestClient, head_of_investigation_user
):
    login = client.post(
        "/auth/login",
        json={"email": head_of_investigation_user.email, "password": "123456"},
    )
    token = login.json()["access_token"]

    response = client.get(
        "/atribuir-tarefas", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200


def test_wrong_role_is_blocked(client: TestClient, investigator_user):
   
    login = client.post(
        "/auth/login",
        json={"email": investigator_user.email, "password": "123456"},
    )
    token = login.json()["access_token"]

    response = client.get(
        "/atribuir-tarefas", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403


def test_no_token_is_blocked(client: TestClient):
    response = client.get("/atribuir-tarefas")
    assert response.status_code == 401