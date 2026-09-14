"""Testes do caso de uso Create Dossie (RF03 / UC03)."""

from uuid import uuid4

import pytest

from app.application.use_cases.create_dossie import CreateDossieInput, CreateDossieUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.infrastructure.repositories.in_memory_dossie_repository import (
    InMemoryDossieRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def investigation_request_repository() -> InMemoryInvestigationRequestRepository:
    return InMemoryInvestigationRequestRepository()


@pytest.fixture
def dossie_repository() -> InMemoryDossieRepository:
    return InMemoryDossieRepository()


@pytest.fixture
def use_case(dossie_repository, investigation_request_repository) -> CreateDossieUseCase:
    return CreateDossieUseCase(dossie_repository, investigation_request_repository)


@pytest.fixture
def existing_investigation_request(investigation_request_repository):
    create_request_use_case = CreateInvestigationRequestUseCase(investigation_request_repository)
    return create_request_use_case.execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.")
    )


def test_main_scenario_creates_dossie_from_existing_request(
    use_case, existing_investigation_request
):
    input_data = CreateDossieInput(
        investigation_request_id=existing_investigation_request.id,
        observations="Primeira observação.",
    )

    dossie = use_case.execute(input_data)

    assert dossie.investigation_request_id == existing_investigation_request.id
    assert dossie.observations == "Primeira observação."
    assert dossie.registration_number
    assert dossie.linked_entity_ids == []


def test_dossie_is_saved_and_can_be_found_afterwards(
    use_case, dossie_repository, existing_investigation_request
):
    dossie = use_case.execute(
        CreateDossieInput(investigation_request_id=existing_investigation_request.id)
    )

    found = dossie_repository.find_by_id(dossie.id)

    assert found is not None
    assert found.id == dossie.id


def test_error_scenario_unknown_investigation_request_raises_exception(use_case):
    input_data = CreateDossieInput(investigation_request_id=uuid4())

    with pytest.raises(ValueError):
        use_case.execute(input_data)

