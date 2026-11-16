from contextlib import contextmanager

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.application.exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
)
from app.domain.investigated_entity import (
    InvestigatedEntity,
    InvestigatedEntityType,
)
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.investigated_entity_model import (
    InvestigatedEntityModel,
)
from app.infrastructure.repositories.sqlalchemy_investigated_entity_repository import (
    SqlAlchemyInvestigatedEntityRepository,
)


@pytest.fixture
def db_url(tmp_path):
    return f"sqlite:///{tmp_path / 'test.db'}"


def open_db(url):
    import app.infrastructure.database.models  # noqa: F401

    engine = create_engine(url)
    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def session_scope(factory):
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def new_entity(document="12.345.678/0001-90", name="Empresa XYZ Ltda"):
    return InvestigatedEntity(
        None,
        name,
        InvestigatedEntityType.ORGANIZATION,
        document,
        "Av. Paulista, 1000",
    )


def test_duplicate_document_is_detected_ignoring_formatting(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        first = repo.add(new_entity("12.345.678/0001-90"))

        with pytest.raises(DuplicateEntityError) as exc:
            repo.add(new_entity("12345678000190", "Outro nome"))

        assert exc.value.existing_entity_id == first.entity_id
        assert repo.find_by_document("12345678000190").entity_id == first.entity_id
        assert len(repo.list_all()) == 1


def test_duplicate_check_hits_database_after_restart(db_url):
    engine, factory = open_db(db_url)
    with session_scope(factory) as session:
        SqlAlchemyInvestigatedEntityRepository(session).add(new_entity())
    engine.dispose()

    engine, factory = open_db(db_url)
    with session_scope(factory) as session:
        with pytest.raises(DuplicateEntityError):
            SqlAlchemyInvestigatedEntityRepository(session).add(new_entity())
    engine.dispose()


def test_update_entity_and_conflicts(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        entity1 = repo.add(new_entity("111"))
        entity2 = repo.add(new_entity("222", "B"))

        entity1.name = "A editada"
        assert repo.update(entity1).name == "A editada"

        entity2.document = "1-1-1"
        with pytest.raises(DuplicateEntityError):
            repo.update(entity2)

        missing_entity = InvestigatedEntity(
            999,
            "Entidade inexistente",
            InvestigatedEntityType.ORGANIZATION,
            "999",
            None,
        )
        with pytest.raises(EntityNotFoundError):
            repo.update(missing_entity)


def test_rollback_on_error(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        SqlAlchemyInvestigatedEntityRepository(session).add(new_entity())

    with pytest.raises(RuntimeError):
        with session_scope(factory) as session:
            session.add(
                InvestigatedEntityModel(
                    name="João",
                    type="person",
                    document="111.444.777-35",
                    document_key="11144477735",
                )
            )
            session.flush()
            raise RuntimeError

    with session_scope(factory) as session:
        assert len(SqlAlchemyInvestigatedEntityRepository(session).list_all()) == 1


def test_entities_without_document_are_persisted(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        first = repo.add(new_entity(document=None, name="Pessoa A"))
        second = repo.add(new_entity(document=None, name="Pessoa B"))

    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        assert repo.get(first.entity_id).document is None
        assert repo.get(second.entity_id).document is None
        assert len(repo.list_all()) == 2


def test_document_can_be_removed_on_update(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        created = SqlAlchemyInvestigatedEntityRepository(session).add(new_entity())

    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        created.document = None
        repo.update(created)

    with session_scope(factory) as session:
        repo = SqlAlchemyInvestigatedEntityRepository(session)
        assert repo.get(created.entity_id).document is None
        assert repo.find_by_document("12.345.678/0001-90") is None
