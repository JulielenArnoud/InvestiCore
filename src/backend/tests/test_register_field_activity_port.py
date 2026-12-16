"""
Tests for RegisterFieldActivityUseCase using only the port.

The use case depends on FieldActivityRepository (a Protocol), so these tests
run with an in-memory fake, without a database.
"""

from datetime import date, time
from types import SimpleNamespace

import pytest

from app.application.dtos.task_dto import RegisterFieldActivityDTO
from app.application.use_cases.register_field_activity_use_case import (
    RegisterFieldActivityUseCase,
)


class InMemoryFieldActivityRepository:
    """Fake that follows the FieldActivityRepository contract."""

    def __init__(self, tasks=None, has_conflict=False):
        self.tasks = tasks or {}
        self.has_conflict = has_conflict
        self.saved = []

    def get_task_by_id(self, task_id):
        return self.tasks.get(task_id)

    def check_time_conflict(self, investigator_id, activity_date, start_time, end_time):
        return self.has_conflict

    def save_activity(self, activity_model):
        self.saved.append(activity_model)
        return activity_model


def _dto():
    return RegisterFieldActivityDTO(
        description="Campana no portão principal",
        activity_date=date(2026, 9, 21),
        start_time=time(8, 0),
        end_time=time(9, 0),
    )


def _task(investigator_id=100, status="Em andamento"):
    return SimpleNamespace(id=1, assigned_investigator_id=investigator_id, status=status)


def test_registers_activity_through_the_port():
    repo = InMemoryFieldActivityRepository(tasks={1: _task()})
    use_case = RegisterFieldActivityUseCase(repo)

    saved = use_case.execute(task_id=1, investigator_id=100, dto=_dto())

    assert saved is repo.saved[0]
    assert len(repo.saved) == 1
    assert float(saved.hours_spent) == 1.0


def test_rejects_overlapping_hours_from_the_port():
    repo = InMemoryFieldActivityRepository(tasks={1: _task()}, has_conflict=True)
    use_case = RegisterFieldActivityUseCase(repo)

    with pytest.raises(ValueError, match="Conflito de horário"):
        use_case.execute(task_id=1, investigator_id=100, dto=_dto())

    assert repo.saved == []


def test_rejects_investigator_not_assigned_to_the_task():
    repo = InMemoryFieldActivityRepository(tasks={1: _task(investigator_id=999)})
    use_case = RegisterFieldActivityUseCase(repo)

    with pytest.raises(PermissionError):
        use_case.execute(task_id=1, investigator_id=100, dto=_dto())
