"""Tests for the Create Dossier use case (RF03 / UC03)."""

from uuid import uuid4

import pytest

from app.application.use_cases.create_dossier import CreateDossierInput, CreateDossierUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.infrastructure.repositories.in_memory_dossier_repository import (
    InMemoryDossierRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def investigation_request_repository() -> InMemoryInvestigationRequestRepository:
    return InMemoryInvestigationRequestRepository()


@pytest.fixture
def dossier_repository() -> InMemoryDossierRepository:
    return InMemoryDossierRepository()


@pytest.fixture
def use_case(dossier_repository, investigation_request_repository) -> CreateDossierUseCase:
    return CreateDossierUseCase(dossier_repository, investigation_request_repository)


@pytest.fixture
def existing_investigation_request(investigation_request_repository):
    create_request_use_case = CreateInvestigationRequestUseCase(investigation_request_repository)
    return create_request_use_case.execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.", consent_given=True)
    )


def test_main_scenario_creates_dossier_from_existing_request(
    use_case, existing_investigation_request
):
    input_data = CreateDossierInput(
        investigation_request_id=existing_investigation_request.id,
        observations="Primeira observação.",
    )

    dossier = use_case.execute(input_data)

    assert dossier.investigation_request_id == existing_investigation_request.id
    assert dossier.observations == "Primeira observação."
    assert dossier.registration_number
    assert dossier.linked_entity_ids == []


def test_dossier_is_saved_and_can_be_found_afterwards(
    use_case, dossier_repository, existing_investigation_request
):
    dossier = use_case.execute(
        CreateDossierInput(investigation_request_id=existing_investigation_request.id)
    )

    found = dossier_repository.find_by_id(dossier.id)

    assert found is not None
    assert found.id == dossier.id


def test_error_scenario_unknown_investigation_request_raises_exception(use_case):
    input_data = CreateDossierInput(investigation_request_id=uuid4())

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_error_scenario_request_without_consent_does_not_create_dossier(
    use_case, dossier_repository, existing_investigation_request
):
    # Contorna o frozen para simular um registro sem consentimento, que a
    # entidade não permite criar diretamente.
    object.__setattr__(existing_investigation_request, "consent_given", False)
    input_data = CreateDossierInput(
        investigation_request_id=existing_investigation_request.id,
    )

    with pytest.raises(ValueError):
        use_case.execute(input_data)

    assert dossier_repository.list_all() == []
