"""Tests for the Assign Task use case (RF01 / UC01)."""

from datetime import date, timedelta
from uuid import uuid4

import pytest

from app.application.use_cases.assign_task import (
    HEAD_OF_INVESTIGATION_ROLE,
    AssignTaskInput,
    AssignTaskUseCase,
    InvestigatorAtCapacityError,
    UnauthorizedRoleError,
)
from app.application.use_cases.create_dossier import (
    CreateDossierInput,
    CreateDossierUseCase,
)
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.domain.task import TaskStatus
from app.infrastructure.repositories.in_memory_dossier_repository import (
    InMemoryDossierRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)
from app.infrastructure.repositories.in_memory_task_repository import (
    InMemoryTaskRepository,
)

TOMORROW = date.today() + timedelta(days=1)
YESTERDAY = date.today() - timedelta(days=1)


@pytest.fixture
def task_repository() -> InMemoryTaskRepository:
    return InMemoryTaskRepository()


@pytest.fixture
def existing_dossier():
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossier_repository = InMemoryDossierRepository()

    request = CreateInvestigationRequestUseCase(
        investigation_request_repository
    ).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.", consent_given=True)
    )
    dossier = CreateDossierUseCase(
        dossier_repository, investigation_request_repository
    ).execute(
        CreateDossierInput(investigation_request_id=request.id)
    )
    return dossier, dossier_repository


@pytest.fixture
def use_case(task_repository, existing_dossier) -> AssignTaskUseCase:
    _, dossier_repository = existing_dossier
    return AssignTaskUseCase(task_repository, dossier_repository)


def _base_input(dossier_id, **overrides) -> AssignTaskInput:
    defaults = dict(
        dossier_id=dossier_id,
        title="Verificar endereço do investigado",
        description="Confirmar endereço residencial atual.",
        due_date=TOMORROW,
        requested_by_role=HEAD_OF_INVESTIGATION_ROLE,
    )
    defaults.update(overrides)
    return AssignTaskInput(**defaults)


def test_main_scenario_assigns_task_to_investigator(use_case, existing_dossier):
    dossier, _ = existing_dossier
    investigator_id = 42

    task = use_case.execute(
        _base_input(dossier.id, investigator_id=investigator_id)
    )

    assert task.dossier_id == dossier.id
    assert task.investigator_id == investigator_id
    assert task.status == TaskStatus.PENDING


def test_alternative_scenario_saves_task_without_assignment(
    use_case, existing_dossier
):
    dossier, _ = existing_dossier

    task = use_case.execute(_base_input(dossier.id))

    assert task.investigator_id is None
    assert task.status == TaskStatus.UNASSIGNED


def test_error_scenario_invalid_due_date_raises_exception(use_case, existing_dossier):
    dossier, _ = existing_dossier

    with pytest.raises(ValueError):
        use_case.execute(_base_input(dossier.id, due_date=YESTERDAY))


def test_error_scenario_investigator_at_capacity_raises_specific_exception(
    use_case, existing_dossier
):
    dossier, _ = existing_dossier
    investigator_id = 42

    for _ in range(3):
        use_case.execute(
            _base_input(dossier.id, investigator_id=investigator_id)
        )

    with pytest.raises(InvestigatorAtCapacityError):
        use_case.execute(
            _base_input(dossier.id, investigator_id=investigator_id)
        )


def test_error_scenario_unknown_case_raises_exception(use_case):
    # O ID do dossiê permanece UUID.
    with pytest.raises(ValueError):
        use_case.execute(_base_input(uuid4()))


def test_error_scenario_wrong_role_is_rejected(use_case, existing_dossier):
    dossier, _ = existing_dossier

    with pytest.raises(UnauthorizedRoleError):
        use_case.execute(
            _base_input(dossier.id, requested_by_role="investigator")
        )