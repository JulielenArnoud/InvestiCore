"""RNF-SEG-03: nenhuma senha ou dado pessoal em texto plano no banco."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.infrastructure.database.base import Base
from app.infrastructure.database.models import UserModel
from app.infrastructure.database.session import get_db
from app.main import app

NAME = "Maria Aparecida Silva"
EMAIL = "maria@exemplo.com"
PASSWORD = "SenhaSecreta#2026"


@pytest.fixture(name="db")
def db_fixture():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    import app.infrastructure.database.models  # noqa: F401

    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(db: Session):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _register(client: TestClient):
    response = client.post(
        "/auth/register",
        json={"name": NAME, "email": EMAIL, "password": PASSWORD},
    )
    assert response.status_code == 201


def _raw_row(db: Session):
    return db.execute(
        text("select name, email, hashed_password from users")
    ).one()


def test_password_is_stored_as_argon2_hash_never_plain(client, db):
    _register(client)
    raw_name, _raw_email, raw_password = _raw_row(db)

    assert raw_password.startswith("$argon2")
    assert PASSWORD not in raw_password


def test_personal_name_is_encrypted_in_the_database(client, db):
    _register(client)
    raw_name, _raw_email, _raw_password = _raw_row(db)

    assert raw_name != NAME
    assert "Maria" not in raw_name
    assert "Silva" not in raw_name


def test_no_column_of_the_row_contains_the_plain_password(client, db):
    _register(client)
    assert PASSWORD not in " ".join(str(value) for value in _raw_row(db))


def test_application_still_reads_the_name_in_plain_text(client, db):
    _register(client)
    db.expire_all()

    user = db.execute(select(UserModel)).scalars().one()
    assert user.name == NAME

    login = client.post("/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert login.status_code == 200
    assert login.json()["user"]["name"] == NAME
