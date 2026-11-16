import dataclasses

import pytest

from app.domain.investigation_request import (
    InvestigationRequest,
    RequestAlreadyDecidedError,
    RequestStatus,
)


def make_request() -> InvestigationRequest:
    return InvestigationRequest(
        case_description="Caso de teste.",
        consent_given=True,
    )


def test_accept_changes_status_and_sets_decision_date():
    original = make_request()

    accepted = original.accept()

    assert accepted.status == RequestStatus.ACCEPTED
    assert accepted.decided_at is not None
    assert accepted.id == original.id
    assert accepted.created_at == original.created_at
    assert original.status == RequestStatus.PENDING


def test_reject_stores_reason():
    rejected = make_request().reject("  Fora do escopo.  ")

    assert rejected.status == RequestStatus.REJECTED
    assert rejected.rejection_reason == "Fora do escopo."


def test_reject_without_reason_is_allowed():
    assert make_request().reject().rejection_reason is None


def test_reject_rejects_too_long_reason():
    with pytest.raises(ValueError):
        make_request().reject("x" * 501)


def test_cannot_decide_twice():
    accepted = make_request().accept()

    with pytest.raises(RequestAlreadyDecidedError):
        accepted.reject("Mudei de ideia.")
    with pytest.raises(RequestAlreadyDecidedError):
        accepted.accept()


def test_direct_assignment_is_blocked():
    request = make_request()

    with pytest.raises(dataclasses.FrozenInstanceError):
        request.status = RequestStatus.ACCEPTED

    assert request.status == RequestStatus.PENDING
