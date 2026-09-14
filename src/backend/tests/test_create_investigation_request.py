"""Testes do caso de uso Create Investigation Request (RF09 / UC09)."""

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
    )

    request = use_case.execute(input_data)

    assert request.case_description == "Suspeita de infidelidade conjugal."
    assert request.client_name == "Maria Silva"
    assert request.status == RequestStatus.PENDING
    assert request.created_at is not None
    assert request.id is not None


def test_alternative_scenario_anonymous_request(use_case):
    input_data = CreateInvestigationRequestInput(case_description="Investigar possível fraude.")

    request = use_case.execute(input_data)

    assert request.client_name is None
    assert request.case_description == "Investigar possível fraude."


def test_error_scenario_empty_description_raises_exception(use_case):
    input_data = CreateInvestigationRequestInput(case_description="   ")

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_error_scenario_description_above_max_length_raises_exception(use_case):
    input_data = CreateInvestigationRequestInput(case_description="a" * 5001)

    with pytest.raises(ValueError):
        use_case.execute(input_data)


def test_whitespace_around_fields_is_trimmed_before_saving(use_case):
    input_data = CreateInvestigationRequestInput(
        case_description="  Caso com espaços.  ",
        client_name="   ",
    )

    request = use_case.execute(input_data)

    assert request.case_description == "Caso com espaços."
    assert request.client_name is None


def test_request_is_available_for_query_after_creation(
    use_case: CreateInvestigationRequestUseCase,
    repository: InMemoryInvestigationRequestRepository,
):
    input_data = CreateInvestigationRequestInput(case_description="Caso de teste.")
    created_request = use_case.execute(input_data)

    found = repository.find_by_id(created_request.id)

    assert found is not None
    assert found.id == created_request.id