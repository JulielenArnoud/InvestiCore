"""RNF-SEG-03: no password or personal data in plain text in the database."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.domain.investigated_entity import InvestigatedEntity, InvestigatedEntityType
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import UserModel
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_investigated_entity_repository import (
    SqlAlchemyInvestigatedEntityRepository,
)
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


def _add_entity(db: Session):
    repository = SqlAlchemyInvestigatedEntityRepository(db)
    repository.add(
        InvestigatedEntity(
            None,
            "Empresa XYZ Ltda",
            InvestigatedEntityType.ORGANIZATION,
            "12.345.678/0001-90",
            "Av. Paulista, 1000",
        )
    )
    db.commit()
    return repository


def test_investigated_entity_personal_data_is_encrypted_in_the_database(db):
    _add_entity(db)

    row = db.execute(
        text("select name, document, document_key, address from investigated_entity")
    ).one()

    stored = " ".join(row)
    for plain in ("Empresa", "12.345.678", "12345678000190", "Paulista"):
        assert plain not in stored


def test_application_still_reads_investigated_entity_in_plain_text(db):
    repository = _add_entity(db)
    db.expire_all()

    entity = repository.find_by_document("12345678000190")

    assert entity is not None
    assert entity.name == "Empresa XYZ Ltda"
    assert entity.document == "12.345.678/0001-90"
    assert entity.address == "Av. Paulista, 1000"

