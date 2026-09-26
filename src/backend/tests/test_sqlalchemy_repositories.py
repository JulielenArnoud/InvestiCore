from datetime import date

import pytest

from app.application.exceptions import (
    DossierNotFoundError,
    DuplicateEntityError,
    EntityNotFoundError,
)
from app.domain.dossier import Dossier
from app.domain.investigated_entity import (
    InvestigatedEntity,
    InvestigatedEntityType,
)
from app.infrastructure.database import (
    create_db_engine,
    create_session_factory,
    init_db,
    session_scope,
)
from app.infrastructure.repositories.sqlalchemy_dossier_repository import (
    SqlAlchemyDossierRepository,
)
from app.infrastructure.repositories.sqlalchemy_investigated_entity_repository import (
    SqlAlchemyInvestigatedEntityRepository,
)


@pytest.fixture
def db_url(tmp_path):
    return f"sqlite:///{tmp_path / 'test.db'}"


def open_db(url):
    engine = create_db_engine(url)
    init_db(engine)
    return engine, create_session_factory(engine)


def new_entity(document="12.345.678/0001-90", name="Empresa XYZ Ltda"):
    return InvestigatedEntity(
        None,
        name,
        InvestigatedEntityType.ORGANIZATION,
        document,
        "Av. Paulista, 1000",
    )


def new_dossier():
    return Dossier(None, 12345.67, date(2023, 10, 5), "Dossiê inicial")


def test_dossier_and_linked_entities_survive_restart(db_url):
    engine, factory = open_db(db_url)
    with session_scope(factory) as session:
        dossiers = SqlAlchemyDossierRepository(session)
        entities = SqlAlchemyInvestigatedEntityRepository(session)

        dossier = dossiers.add(new_dossier())
        entity1 = entities.add(new_entity())
        entity2 = entities.add(new_entity("111.444.777-35", "João"))

        dossiers.link_entity(dossier.dossier_id, entity1.entity_id)
        dossiers.link_entity(dossier.dossier_id, entity2.entity_id)

    engine.dispose()

    engine, factory = open_db(db_url)
    with session_scope(factory) as session:
        dossiers = SqlAlchemyDossierRepository(session)
        loaded = dossiers.get(1)

        assert loaded.registration_number == 12345.67
        assert loaded.creation_date == date(2023, 10, 5)
        assert [entity.name for entity in dossiers.list_entities(1)] == [
            "Empresa XYZ Ltda",
            "João",
        ]

    engine.dispose()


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


def test_many_to_many_and_unlink_keeps_entity(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        dossiers = SqlAlchemyDossierRepository(session)
        entities = SqlAlchemyInvestigatedEntityRepository(session)

        dossier1 = dossiers.add(new_dossier())
        dossier2 = dossiers.add(new_dossier())
        entity = entities.add(new_entity())

        dossiers.link_entity(dossier1.dossier_id, entity.entity_id)
        dossiers.link_entity(dossier1.dossier_id, entity.entity_id)
        dossiers.link_entity(dossier2.dossier_id, entity.entity_id)

        assert len(dossiers.list_entities(dossier1.dossier_id)) == 1
        assert len(dossiers.list_entities(dossier2.dossier_id)) == 1

        dossiers.unlink_entity(dossier1.dossier_id, entity.entity_id)

        assert dossiers.list_entities(dossier1.dossier_id) == []
        assert len(dossiers.list_entities(dossier2.dossier_id)) == 1
        assert entities.get(entity.entity_id) is not None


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


def test_link_errors_and_rollback(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as session:
        dossiers = SqlAlchemyDossierRepository(session)
        entities = SqlAlchemyInvestigatedEntityRepository(session)
        dossier = dossiers.add(new_dossier())

        with pytest.raises(DossierNotFoundError):
            dossiers.link_entity(999, 1)

        with pytest.raises(EntityNotFoundError):
            dossiers.link_entity(dossier.dossier_id, 999)

    with pytest.raises(RuntimeError):
        with session_scope(factory) as session:
            SqlAlchemyDossierRepository(session).add(new_dossier())
            raise RuntimeError

    with session_scope(factory) as session:
        assert len(SqlAlchemyDossierRepository(session).list_all()) == 1