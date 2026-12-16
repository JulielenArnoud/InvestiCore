from datetime import date

import pytest

from app.application.ports.diligence_report_repository import (
    DiligenceReportDetails,
    ReportExpenseContext,
    ReportTaskContext,
    StoredAttachment,
)
from app.application.use_cases.get_diligence_report import GetDiligenceReportUseCase
from app.application.use_cases.list_pending_reports import ListPendingReportsUseCase
from app.application.use_cases.review_diligence_report import (
    ReviewDiligenceReportUseCase,
)
from app.application.use_cases.submit_diligence_report import (
    ReportUpload,
    SubmitDiligenceReportUseCase,
)
from app.application.use_cases.update_diligence_report import (
    UpdateDiligenceReportUseCase,
)
from app.domain.diligence_report import DiligenceReport, DiligenceReportStatus


class InMemoryReportRepository:
    def __init__(self):
        self.task = ReportTaskContext(
            task_id=4,
            case_id=9,
            investigator_id=7,
            status="in_progress",
            title="Diligência externa",
        )
        self.expenses = [
            ReportExpenseContext(
                expense_id=12,
                case_id=9,
                description="Deslocamento",
                amount=18.5,
                expense_date=date(2026, 9, 1),
                expense_type="TRANSPORTE",
            )
        ]
        self.report = None
        self.task_status = self.task.status
        self.pending = []

    def get_task_context(self, task_id):
        return self.task if task_id == self.task.task_id else None

    def get_expense_contexts(self, expense_ids):
        return [expense for expense in self.expenses if expense.expense_id in expense_ids]

    def create_report(self, report, expense_ids, attachments):
        report.report_id = 22
        report.expense_ids = list(expense_ids)
        report.attachments = list(attachments)
        self.report = report
        self.task_status = "awaiting_approval"
        return report

    def update_report(self, report, expense_ids, attachments):
        report.expense_ids = list(expense_ids)
        report.attachments.extend(attachments)
        self.report = report
        self.task_status = "awaiting_approval"
        return report

    def list_pending_reports(self):
        return self.pending

    def find_report(self, report_id):
        return self.report if self.report and self.report.report_id == report_id else None

    def get_report_details(self, report_id):
        report = self.find_report(report_id)
        if report is None:
            return None
        return DiligenceReportDetails(
            report=report,
            task_title=self.task.title,
            case_id=self.task.case_id,
            case_title="Caso Norte",
            investigator_name="Diego Investigador",
            expenses=self.expenses,
        )

    def save_review(self, report, task_status):
        self.report = report
        self.task_status = task_status
        return report


class InMemoryAttachmentStorage:
    def __init__(self):
        self.files = {}

    def save(self, report_id, filename, content_type, content):
        key = f"{report_id}/{filename}"
        self.files[key] = content
        return StoredAttachment(
            storage_key=key,
            filename=filename,
            content_type=content_type,
            size_bytes=len(content),
            checksum="sha256:test",
        )

    def delete(self, storage_key):
        self.files.pop(storage_key, None)


def test_submission_creates_pending_report_and_links_same_case_expense():
    repository = InMemoryReportRepository()
    storage = InMemoryAttachmentStorage()
    use_case = SubmitDiligenceReportUseCase(repository, storage)

    report = use_case.execute(
        task_id=4,
        investigator_id=7,
        content="Entrevista realizada no local.",
        expense_ids=[12],
        uploads=[],
    )

    assert report.status is DiligenceReportStatus.AWAITING_APPROVAL
    assert report.report_id == 22
    assert report.expense_ids == [12]
    assert repository.task_status == "awaiting_approval"


def test_investigator_cannot_submit_report_for_another_investigators_task():
    repository = InMemoryReportRepository()
    use_case = SubmitDiligenceReportUseCase(repository, InMemoryAttachmentStorage())

    with pytest.raises(PermissionError):
        use_case.execute(
            task_id=4,
            investigator_id=88,
            content="Relato",
            expense_ids=[],
            uploads=[],
        )

    assert repository.report is None


def test_submission_rejects_expense_from_another_case():
    repository = InMemoryReportRepository()
    repository.expenses = [
        ReportExpenseContext(
            expense_id=12,
            case_id=999,
            description="Deslocamento",
            amount=18.5,
            expense_date=date(2026, 9, 1),
            expense_type="TRANSPORTE",
        )
    ]
    use_case = SubmitDiligenceReportUseCase(repository, InMemoryAttachmentStorage())

    with pytest.raises(ValueError, match="despesa"):
        use_case.execute(
            task_id=4,
            investigator_id=7,
            content="Relato",
            expense_ids=[12],
            uploads=[],
        )

    assert repository.report is None


def test_submission_removes_saved_attachments_if_report_persistence_fails():
    repository = InMemoryReportRepository()

    def fail_create(*_args):
        raise RuntimeError("database unavailable")

    repository.create_report = fail_create
    storage = InMemoryAttachmentStorage()
    use_case = SubmitDiligenceReportUseCase(repository, storage)

    with pytest.raises(RuntimeError, match="database unavailable"):
        use_case.execute(
            task_id=4,
            investigator_id=7,
            content="Relato",
            expense_ids=[],
            uploads=[ReportUpload("photo.jpg", "image/jpeg", b"image-bytes")],
        )

    assert storage.files == {}


def test_pending_list_returns_repository_results_without_other_statuses():
    repository = InMemoryReportRepository()
    pending = DiligenceReport(task_id=4, investigator_id=7, content="Pendente")
    repository.pending = [pending]

    result = ListPendingReportsUseCase(repository).execute()

    assert result == [pending]


def test_report_detail_raises_not_found_when_report_was_deleted():
    use_case = GetDiligenceReportUseCase(InMemoryReportRepository())

    with pytest.raises(LookupError, match="não encontrado"):
        use_case.execute(report_id=404)


def test_investigator_resubmits_report_after_revision_and_task_returns_to_approval():
    repository = InMemoryReportRepository()
    repository.report = DiligenceReport(
        report_id=22,
        task_id=4,
        investigator_id=7,
        content="Versão inicial",
        status=DiligenceReportStatus.NEEDS_REVISION,
    )
    storage = InMemoryAttachmentStorage()

    report = UpdateDiligenceReportUseCase(repository, storage).execute(
        report_id=22,
        investigator_id=7,
        content="Versão revisada",
        expense_ids=[12],
        uploads=[],
    )

    assert report.content == "Versão revisada"
    assert report.status is DiligenceReportStatus.AWAITING_APPROVAL
    assert repository.task_status == "awaiting_approval"


def test_approval_and_revision_update_task_status_atomically_through_repository():
    repository = InMemoryReportRepository()
    repository.report = DiligenceReport(
        report_id=22,
        task_id=4,
        investigator_id=7,
        content="Relato",
    )
    use_case = ReviewDiligenceReportUseCase(repository)

    approved = use_case.approve(report_id=22, reviewer_id=2)
    assert approved.status is DiligenceReportStatus.APPROVED
    assert repository.task_status == "completed"

    repository.report = DiligenceReport(
        report_id=23,
        task_id=4,
        investigator_id=7,
        content="Outro relato",
    )
    returned = use_case.request_revision(
        report_id=23,
        reviewer_id=2,
        comment="Adicionar o horário da diligência",
    )
    assert returned.status is DiligenceReportStatus.NEEDS_REVISION
    assert repository.task_status == "in_progress"


def test_review_of_missing_report_returns_not_found():
    use_case = ReviewDiligenceReportUseCase(InMemoryReportRepository())

    with pytest.raises(LookupError, match="não encontrado"):
        use_case.approve(report_id=404, reviewer_id=2)
