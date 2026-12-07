from datetime import date

import pytest

from app.domain.investigation_request import (
    InvestigationRequest,
    RequestAlreadyDecidedError,
    RequestStatus,
)
from app.domain.request_state import request_state_of
from app.domain.task import Task, TaskStatus
from app.domain.task_state import state_of, validate_transition


def _task(status):
    task = Task.criar_tarefa(
        {"description": "Tarefa de teste", "deadline": date(2099, 1, 1)}
    )
    task.set_status(status)
    return task


def _request(status=RequestStatus.PENDING):
    return InvestigationRequest(
        case_description="Caso de teste",
        consent_given=True,
        status=status,
    )


# ---- State em Task ----

def test_submit_for_approval_moves_task_in_progress_to_awaiting_approval():
    task = _task(TaskStatus.IN_PROGRESS)
    task.submit_for_approval()
    assert task.status == TaskStatus.AWAITING_APPROVAL


def test_submit_for_approval_rejects_task_that_is_not_in_progress():
    task = _task(TaskStatus.PENDING)
    with pytest.raises(ValueError, match="Somente tarefas em andamento"):
        task.submit_for_approval()


def test_return_for_revision_goes_back_to_in_progress():
    task = _task(TaskStatus.AWAITING_APPROVAL)
    task.return_for_revision()
    assert task.status == TaskStatus.IN_PROGRESS


def test_complete_after_approval_completes_the_task():
    task = _task(TaskStatus.AWAITING_APPROVAL)
    task.complete_after_approval()
    assert task.status == TaskStatus.COMPLETED


@pytest.mark.parametrize("method", ["return_for_revision", "complete_after_approval"])
def test_review_actions_require_awaiting_approval(method):
    task = _task(TaskStatus.IN_PROGRESS)
    with pytest.raises(ValueError, match="Somente tarefas aguardando"):
        getattr(task, method)()


def test_awaiting_approval_is_a_known_state():
    state = state_of(TaskStatus.AWAITING_APPROVAL)
    assert state.name == "Aguardando aprovação"
    assert state.accepts_activities is True


def test_transitions_involving_awaiting_approval():
    validate_transition("in_progress", "awaiting_approval")
    validate_transition("awaiting_approval", "completed")
    with pytest.raises(ValueError, match="Não é possível mudar"):
        validate_transition("pending", "awaiting_approval")


# ---- State em InvestigationRequest ----

@pytest.mark.parametrize("status", [RequestStatus.PENDING, RequestStatus.UNDER_REVIEW])
def test_open_requests_can_be_decided(status):
    assert request_state_of(status).can_be_decided is True
    assert _request(status).accept().status == RequestStatus.ACCEPTED


@pytest.mark.parametrize("status", [RequestStatus.ACCEPTED, RequestStatus.REJECTED])
def test_decided_requests_cannot_be_decided_again(status):
    request = _request(status)
    assert request_state_of(status).can_be_decided is False
    with pytest.raises(RequestAlreadyDecidedError):
        request.accept()
    with pytest.raises(RequestAlreadyDecidedError):
        request.reject("motivo")


def test_unknown_request_status_is_rejected():
    with pytest.raises(ValueError, match="desconhecido"):
        request_state_of("archived")