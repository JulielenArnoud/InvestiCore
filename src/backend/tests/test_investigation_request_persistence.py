from datetime import timezone

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.domain.investigation_request import InvestigationRequest
from app.infrastructure.database.base import Base
from app.infrastructure.repositories.sqlalchemy_investigation_request_repository import (
    SqlAlchemyInvestigationRequestRepository,
)


@pytest.fixture(name="factory")
def factory_fixture():
    import app.infrastructure.database.models  # noqa: F401

    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def test_saved_request_keeps_consent_after_reopening_the_session(factory):
    request = InvestigationRequest(
        case_description="Suspeita de desvio de verba.",
        client_name="Maria Silva",
        consent_given=True,
    )
    with factory() as session:
        SqlAlchemyInvestigationRequestRepository(session).save(request)

    with factory() as session:
        loaded = SqlAlchemyInvestigationRequestRepository(session).find_by_id(request.id)

    assert loaded is not None
    assert loaded.consent_given is True
    assert loaded.consent_at == request.consent_at
    assert loaded.created_at.tzinfo is not None
    assert loaded.created_at.astimezone(timezone.utc) == request.created_at


def test_personal_fields_are_encrypted_at_rest(factory):
    request = InvestigationRequest(
        case_description="Descrição sigilosa do caso.",
        client_name="Maria Silva",
        consent_given=True,
    )
    with factory() as session:
        SqlAlchemyInvestigationRequestRepository(session).save(request)
        raw = session.execute(
            text("select case_description, client_name from investigation_requests")
        ).one()

    assert "Maria Silva" not in raw.client_name
    assert "sigilosa" not in raw.case_description


def test_anonymous_request_is_stored_without_name(factory):
    request = InvestigationRequest(case_description="Caso anônimo.", consent_given=True)
    with factory() as session:
        repository = SqlAlchemyInvestigationRequestRepository(session)
        repository.save(request)
        assert repository.list_all()[0].client_name is None
