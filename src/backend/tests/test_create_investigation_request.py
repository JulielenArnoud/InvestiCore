"""Tests for the Create Investigation Request use case (RF09 / UC09)."""

import pytest

from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.domain.investigation_request import RequestStatus
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def repository() -> InMemoryInvestigationRequestRepository:
    return InMemoryInvestigationRequestRepository()


@pytest.fixture
def use_case(
    repository: InMemoryInvestigationRequestRepository,
) -> CreateInvestigationRequestUseCase:
    return CreateInvestigationRequestUseCase(repository)


def test_main_scenario_registers_identified_request(use_case):
    input_data = CreateInvestigationRequestInput(
        case_description="Suspeita de infidelidade conjugal.",
        client_name="Maria Silva",
        consent_given=True,
    )

    request = use_case.execute(input_data)

    assert request.case_description == "Suspeita de infidelidade conjugal."
    assert request.client_name == "Maria Silva"
    assert request.status == RequestStatus.PENDING
    assert request.created_at is not None
    assert request.id is not None


def test_alternative_scenario_anonymous_request(use_case):
    input_data = CreateInvestigationRequestInput(case_description="Investigar possível fraude.", consent_given=True)

    request = use_case.execute(input_data)

    assert request.client_name is None
    assert request.case_description == "Investigar possível fraude."


def test_error_scenario_empty_description_raises_exception(use_case):
    input_data = CreateInvestigationRequestInput(case_description="   ", consent_given=True)

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_error_scenario_description_without_letters_raises_exception(use_case):
    input_data = CreateInvestigationRequestInput(case_description="123456", consent_given=True)

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_error_scenario_description_above_max_length_raises_exception(use_case):
    input_data = CreateInvestigationRequestInput(case_description="a" * 5001, consent_given=True)

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_whitespace_around_fields_is_trimmed_before_saving(use_case):
    input_data = CreateInvestigationRequestInput(
        case_description="  Caso com espaços.  ",
        client_name="   ",
        consent_given=True,
    )

    request = use_case.execute(input_data)

    assert request.case_description == "Caso com espaços."
    assert request.client_name is None


def test_request_is_available_for_query_after_creation(
    use_case: CreateInvestigationRequestUseCase,
    repository: InMemoryInvestigationRequestRepository,
):
    input_data = CreateInvestigationRequestInput(case_description="Caso de teste.", consent_given=True)
    created_request = use_case.execute(input_data)

    found = repository.find_by_id(created_request.id)

    assert found is not None
    assert found.id == created_request.id


def test_error_scenario_missing_consent_raises_exception(use_case, repository):
    input_data = CreateInvestigationRequestInput(case_description="Caso de teste.")

    with pytest.raises(ValueError):
        use_case.execute(input_data)

    assert repository.list_all() == []


def test_consent_is_registered_with_timestamp(use_case):
    input_data = CreateInvestigationRequestInput(
        case_description="Caso de teste.", consent_given=True
    )

    request = use_case.execute(input_data)

    assert request.consent_given is True
    assert request.consent_at is not None
