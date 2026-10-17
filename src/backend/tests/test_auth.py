import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import AccessDeniedLogModel, UserModel
from app.infrastructure.database.session import get_db
from app.main import app

PASSWORD = "senha-segura-123"

USERS = {
    Role.CLIENT: "cliente@investicore.dev",
    Role.BACKOFFICE_ANALYST: "analista@investicore.dev",
    Role.HEAD_OF_INVESTIGATION: "chefe@investicore.dev",
    Role.INVESTIGATOR: "investigador@investicore.dev",
    Role.FORENSIC_EXPERT: "perito@investicore.dev",
}

# rota -> único perfil autorizado
PROTECTED_ROUTES = {
    "/api/v1/task-assignments": Role.HEAD_OF_INVESTIGATION,
    "/api/v1/investigated-entities": Role.BACKOFFICE_ANALYST,
    "/api/v1/investigation-requests": Role.BACKOFFICE_ANALYST,
}


@pytest.fixture(name="db")
def db_fixture():
    # 'sqlite://' + StaticPool: um único banco em memória compartilhado por todas
    # as conexões do teste (inclusive as abertas pelo TestClient).
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    import app.infrastructure.database.models  # noqa: F401

    Base.metadata.create_all(engine)
    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    with testing_session() as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(db: Session):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(name="users")
def users_fixture(db: Session):
    for role, email in USERS.items():
        db.add(
            UserModel(
                name=role.value,
                email=email,
                hashed_password=hash_password(PASSWORD),
                role=role,
            )
        )
    db.commit()


def _token(client: TestClient, role: Role) -> str:
    response = client.post(
        "/auth/login",
        json={"email": USERS[role], "password": PASSWORD},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_login_with_correct_credentials(client: TestClient, users):
    response = client.post(
        "/auth/login",
        json={
            "email": USERS[Role.HEAD_OF_INVESTIGATION],
            "password": PASSWORD,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["role"] == "Head of Investigation"
    assert "access_token" in body


def test_login_with_wrong_password_fails(client: TestClient, users):
    response = client.post(
        "/auth/login",
        json={"email": USERS[Role.CLIENT], "password": "errada"},
    )
    assert response.status_code == 401


def test_register_creates_client_persisted_in_database(
    client: TestClient,
    db: Session,
):
    response = client.post(
        "/auth/register",
        json={
            "name": "Maria Silva",
            "email": "Maria@Exemplo.com",
            "password": PASSWORD,
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "Client"

    saved = db.execute(select(UserModel)).scalars().one()
    assert saved.email == "maria@exemplo.com"
    assert saved.role == Role.CLIENT
    assert saved.hashed_password != PASSWORD


def test_register_duplicate_email_returns_409(client: TestClient, users):
    response = client.post(
        "/auth/register",
        json={
            "name": "Outra Pessoa",
            "email": USERS[Role.CLIENT],
            "password": PASSWORD,
        },
    )
    assert response.status_code == 409


def test_register_rejects_password_shorter_than_eight_characters(
    client: TestClient,
    db: Session,
):
    response = client.post(
        "/auth/register",
        json={
            "name": "Maria Silva",
            "email": "maria@exemplo.com",
            "password": "1234567",
        },
    )
    assert response.status_code == 422
    assert db.execute(select(UserModel)).scalars().all() == []


def test_login_response_includes_user_id(client: TestClient, users):
    response = client.post(
        "/auth/login",
        json={
            "email": USERS[Role.INVESTIGATOR],
            "password": PASSWORD,
        },
    )
    assert isinstance(response.json()["user"]["id"], int)


def test_me_returns_the_authenticated_user(client: TestClient, users):
    response = client.get(
        "/auth/me",
        headers=_auth(_token(client, Role.CLIENT)),
    )
    assert response.status_code == 200
    assert response.json()["email"] == USERS[Role.CLIENT]
    assert client.get("/auth/me").status_code == 401


def test_no_token_is_blocked(client: TestClient):
    for path in PROTECTED_ROUTES:
        assert client.get(path).status_code == 401


@pytest.mark.parametrize("path,allowed_role", PROTECTED_ROUTES.items())
def test_only_the_authorized_role_passes(
    client: TestClient,
    users,
    path,
    allowed_role,
):
    for role in Role:
        response = client.get(
            path,
            headers=_auth(_token(client, role)),
        )
        expected = 200 if role == allowed_role else 403
        assert response.status_code == expected, f"{role.value} em {path}"


def test_denied_access_is_logged(client: TestClient, users, db: Session):
    token = _token(client, Role.INVESTIGATOR)
    response = client.get(
        "/api/v1/task-assignments",
        headers=_auth(token),
    )
    assert response.status_code == 403

    entries = db.execute(select(AccessDeniedLogModel)).scalars().all()
    assert len(entries) == 1
    entry = entries[0]
    assert entry.user_email == USERS[Role.INVESTIGATOR]
    assert entry.user_role == "Investigator"
    assert entry.method == "GET"
    assert entry.path == "/api/v1/task-assignments"
    assert entry.required_roles == "Head of Investigation"


def test_allowed_access_is_not_logged(client: TestClient, users, db: Session):
    token = _token(client, Role.HEAD_OF_INVESTIGATION)
    assert (
        client.get(
            "/api/v1/task-assignments",
            headers=_auth(token),
        ).status_code
        == 200
    )
    assert db.execute(select(AccessDeniedLogModel)).scalars().all() == []


def test_access_denied_log_is_immutable(client: TestClient, users, db: Session):
    token = _token(client, Role.CLIENT)
    client.get("/api/v1/task-assignments", headers=_auth(token))
    entry = db.execute(select(AccessDeniedLogModel)).scalars().one()

    entry.path = "/outra-rota"
    with pytest.raises(RuntimeError):
        db.commit()
    db.rollback()

    db.delete(entry)
    with pytest.raises(RuntimeError):
        db.commit()
    db.rollback()
