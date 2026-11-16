import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth.login_rate_limiter import (
    LOCKOUT_SECONDS,
    MAX_FAILED_ATTEMPTS,
    LoginRateLimiter,
    get_login_rate_limiter,
)
from app.core.security import hash_password
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import UserModel
from app.infrastructure.database.session import get_db
from app.main import app

EMAIL = "cliente@investicore.dev"
OTHER_EMAIL = "analista@investicore.dev"
PASSWORD = "senha-segura-123"


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture(name="db")
def db_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    import app.infrastructure.database.models  # noqa: F401

    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with testing_session() as session:
        for email, role in ((EMAIL, Role.CLIENT), (OTHER_EMAIL, Role.BACKOFFICE_ANALYST)):
            session.add(
                UserModel(
                    name=role.value,
                    email=email,
                    hashed_password=hash_password(PASSWORD),
                    role=role,
                )
            )
        session.commit()
        yield session


@pytest.fixture(name="clock")
def clock_fixture():
    return FakeClock()


@pytest.fixture(name="client")
def client_fixture(db: Session, clock: FakeClock):
    limiter = LoginRateLimiter(clock=clock)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_login_rate_limiter] = lambda: limiter
    yield TestClient(app)
    app.dependency_overrides.clear()


def login(client: TestClient, email: str, password: str):
    return client.post("/auth/login", json={"email": email, "password": password})


def fail_logins(client: TestClient, email: str, times: int) -> None:
    for _ in range(times):
        assert login(client, email, "senha-errada").status_code == 401


def test_login_is_blocked_after_too_many_failures(client: TestClient):
    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS)

    response = login(client, EMAIL, PASSWORD)

    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) == LOCKOUT_SECONDS
    assert "Muitas tentativas" in response.json()["detail"]


def test_login_is_released_after_lockout_period(client: TestClient, clock: FakeClock):
    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS)
    clock.now += LOCKOUT_SECONDS

    response = login(client, EMAIL, PASSWORD)

    assert response.status_code == 200


def test_successful_login_resets_failure_count(client: TestClient):
    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS - 1)
    assert login(client, EMAIL, PASSWORD).status_code == 200

    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS - 1)

    assert login(client, EMAIL, PASSWORD).status_code == 200


def test_old_failures_do_not_count_towards_lockout(client: TestClient, clock: FakeClock):
    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS - 1)
    clock.now += LOCKOUT_SECONDS + 1

    fail_logins(client, EMAIL, 1)

    assert login(client, EMAIL, PASSWORD).status_code == 200


def test_lockout_applies_only_to_the_blocked_email(client: TestClient):
    fail_logins(client, EMAIL, MAX_FAILED_ATTEMPTS)

    assert login(client, OTHER_EMAIL, PASSWORD).status_code == 200
    assert login(client, EMAIL.upper(), PASSWORD).status_code == 429
