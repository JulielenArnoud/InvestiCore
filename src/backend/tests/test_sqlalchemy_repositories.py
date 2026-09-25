from datetime import date

import pytest

from app.application.exceptions import (
    DossierNotFoundError,
    DuplicateEntityError,
    EntityNotFoundError,
)
from app.domain.dossier import Dossier
from app.domain.investigated_entity import InvestigatedEntity
from app.infrastructure.database import (
    create_db_engine,
    create_session_factory,
    init_db,
    session_scope,
)
from app.infrastructure.repositories.sqlalchemy_dossier_repository import SqlAlchemyDossierRepository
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
    return InvestigatedEntity(None, name, "Pessoa Jurídica", document, "Av. Paulista, 1000")


def new_dossier():
    return Dossier(None, 12345.67, date(2023, 10, 5), "Dossiê inicial")


def test_dossier_and_linked_entities_survive_restart(db_url):
    engine, factory = open_db(db_url)
    with session_scope(factory) as s:
        dossiers, entities = SqlAlchemyDossierRepository(s), SqlAlchemyInvestigatedEntityRepository(s)
        d = dossiers.add(new_dossier())
        e1 = entities.add(new_entity())
        e2 = entities.add(new_entity("111.444.777-35", "João"))
        dossiers.link_entity(d.dossier_id, e1.entity_id)
        dossiers.link_entity(d.dossier_id, e2.entity_id)
    engine.dispose()  # "reinicia o servidor"

    engine, factory = open_db(db_url)
    with session_scope(factory) as s:
        dossiers = SqlAlchemyDossierRepository(s)
        loaded = dossiers.get(1)
        assert loaded.registration_number == 12345.67
        assert loaded.creation_date == date(2023, 10, 5)
        assert [e.name for e in dossiers.list_entities(1)] == ["Empresa XYZ Ltda", "João"]
    engine.dispose()


def test_duplicate_document_is_detected_ignoring_formatting(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as s:
        repo = SqlAlchemyInvestigatedEntityRepository(s)
        first = repo.add(new_entity("12.345.678/0001-90"))
        with pytest.raises(DuplicateEntityError) as exc:
            repo.add(new_entity("12345678000190", "Outro nome"))
        assert exc.value.existing_entity_id == first.entity_id
        assert repo.find_by_document("12345678000190").entity_id == first.entity_id
        assert len(repo.list_all()) == 1  # sessão continua utilizável após o erro


def test_duplicate_check_hits_database_after_restart(db_url):
    engine, factory = open_db(db_url)
    with session_scope(factory) as s:
        SqlAlchemyInvestigatedEntityRepository(s).add(new_entity())
    engine.dispose()

    engine, factory = open_db(db_url)
    with session_scope(factory) as s, pytest.raises(DuplicateEntityError):
        SqlAlchemyInvestigatedEntityRepository(s).add(new_entity())
    engine.dispose()


def test_many_to_many_and_unlink_keeps_entity(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as s:
        dossiers, entities = SqlAlchemyDossierRepository(s), SqlAlchemyInvestigatedEntityRepository(s)
        d1, d2 = dossiers.add(new_dossier()), dossiers.add(new_dossier())
        e = entities.add(new_entity())
        dossiers.link_entity(d1.dossier_id, e.entity_id)
        dossiers.link_entity(d1.dossier_id, e.entity_id)  # idempotente
        dossiers.link_entity(d2.dossier_id, e.entity_id)
        assert len(dossiers.list_entities(d1.dossier_id)) == 1
        assert len(dossiers.list_entities(d2.dossier_id)) == 1

        dossiers.unlink_entity(d1.dossier_id, e.entity_id)
        assert dossiers.list_entities(d1.dossier_id) == []
        assert len(dossiers.list_entities(d2.dossier_id)) == 1
        assert entities.get(e.entity_id) is not None


def test_update_entity_and_conflicts(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as s:
        repo = SqlAlchemyInvestigatedEntityRepository(s)
        a = repo.add(new_entity("111"))
        b = repo.add(new_entity("222", "B"))
        a.name = "A editada"
        assert repo.update(a).name == "A editada"
        b.document = "1-1-1"
        with pytest.raises(DuplicateEntityError):
            repo.update(b)
        with pytest.raises(EntityNotFoundError):
            repo.update(InvestigatedEntity(999, "x", "y", "999", None))


def test_link_errors_and_rollback(db_url):
    _, factory = open_db(db_url)
    with session_scope(factory) as s:
        dossiers, entities = SqlAlchemyDossierRepository(s), SqlAlchemyInvestigatedEntityRepository(s)
        d = dossiers.add(new_dossier())
        with pytest.raises(DossierNotFoundError):
            dossiers.link_entity(999, 1)
        with pytest.raises(EntityNotFoundError):
            dossiers.link_entity(d.dossier_id, 999)

    with pytest.raises(RuntimeError):  # erro no meio => nada é persistido
        with session_scope(factory) as s:
            SqlAlchemyDossierRepository(s).add(new_dossier())
            raise RuntimeError
    with session_scope(factory) as s:
        assert len(SqlAlchemyDossierRepository(s).list_all()) == 1
