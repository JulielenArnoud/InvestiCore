from app.domain.diligence_report import DiligenceReport, DiligenceReportStatus


def test_new_report_waits_for_approval():
    report = DiligenceReport(task_id=12, investigator_id=7, content="Relato da diligência")

    assert report.status is DiligenceReportStatus.AWAITING_APPROVAL
    assert report.submitted_at is not None
    assert report.review_events == []


def test_approval_records_reviewer_and_completes_report():
    report = DiligenceReport(task_id=12, investigator_id=7, content="Relato")

    report.approve(reviewer_id=2)

    assert report.status is DiligenceReportStatus.APPROVED
    assert report.review_events[-1].reviewer_id == 2
    assert report.review_events[-1].comment is None
    assert report.review_events[-1].created_at is not None


def test_revision_requires_non_whitespace_comment_and_can_be_resubmitted():
    report = DiligenceReport(task_id=12, investigator_id=7, content="Relato")

    try:
        report.request_revision(reviewer_id=2, comment="  \n ")
    except ValueError as error:
        assert "comentário" in str(error).lower()
    else:
        raise AssertionError("comentário em branco deveria ser recusado")

    assert report.status is DiligenceReportStatus.AWAITING_APPROVAL
    report.request_revision(reviewer_id=2, comment="Incluir horário da diligência")
    assert report.status is DiligenceReportStatus.NEEDS_REVISION
    assert report.review_comment == "Incluir horário da diligência"

    report.resubmit(content="Relato revisado")
    assert report.status is DiligenceReportStatus.AWAITING_APPROVAL
    assert report.content == "Relato revisado"
    assert len(report.review_events) == 1


def test_report_cannot_be_reviewed_twice_without_resubmission():
    report = DiligenceReport(task_id=12, investigator_id=7, content="Relato")
    report.approve(reviewer_id=2)

    try:
        report.request_revision(reviewer_id=3, comment="Revisar")
    except ValueError as error:
        assert "aguardando aprovação" in str(error).lower()
    else:
        raise AssertionError("relatório aprovado não deveria aceitar outra decisão")


# --- Padrão State -----------------------------------------------------------
import pytest

from app.domain.diligence_report import (
    ApprovedState,
    AwaitingApprovalState,
    NeedsRevisionState,
)


def test_state_follows_status_through_the_whole_flow():
    report = DiligenceReport(task_id=1, investigator_id=7, content="Relato")
    assert isinstance(report.state, AwaitingApprovalState)

    report.request_revision(reviewer_id=2, comment="Ajustar")
    assert isinstance(report.state, NeedsRevisionState)

    report.resubmit("Relato novo")
    assert isinstance(report.state, AwaitingApprovalState)

    report.approve(reviewer_id=2)
    assert isinstance(report.state, ApprovedState)


@pytest.mark.parametrize("action", ["approve", "request_revision", "resubmit"])
def test_approved_state_is_final(action):
    report = DiligenceReport(task_id=1, investigator_id=7, content="Relato")
    report.approve(reviewer_id=2)
    args = {"approve": (2,), "request_revision": (2, "x"), "resubmit": ("novo",)}[action]

    with pytest.raises(ValueError):
        getattr(report, action)(*args)
    assert report.status is DiligenceReportStatus.APPROVED


def test_resubmit_is_rejected_while_awaiting_approval():
    report = DiligenceReport(task_id=1, investigator_id=7, content="Relato")

    with pytest.raises(ValueError, match="em revisão"):
        report.resubmit("novo")


def test_needs_revision_cannot_be_approved_directly():
    report = DiligenceReport(task_id=1, investigator_id=7, content="Relato")
    report.request_revision(reviewer_id=2, comment="Ajustar")

    with pytest.raises(ValueError, match="aguardando aprovação"):
        report.approve(reviewer_id=2)
