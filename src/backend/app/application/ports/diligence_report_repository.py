"""Persistence boundary used by the diligence report use cases."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol

from app.domain.diligence_report import DiligenceReport, ReportAttachment


@dataclass(frozen=True)
class ReportTaskContext:
    task_id: int
    case_id: int | None
    investigator_id: int
    status: str
    title: str


@dataclass(frozen=True)
class ReportExpenseContext:
    expense_id: int
    case_id: int
    description: str
    amount: Decimal
    expense_date: date
    expense_type: str


@dataclass(frozen=True)
class DiligenceReportDetails:
    report: DiligenceReport
    task_title: str
    case_id: int | None
    case_title: str | None
    investigator_name: str
    expenses: list[ReportExpenseContext]


@dataclass(frozen=True)
class StoredAttachment:
    storage_key: str
    filename: str
    content_type: str
    size_bytes: int
    checksum: str

    def to_domain(self) -> ReportAttachment:
        return ReportAttachment(
            storage_key=self.storage_key,
            filename=self.filename,
            content_type=self.content_type,
            size_bytes=self.size_bytes,
            checksum=self.checksum,
        )


class DiligenceReportRepository(Protocol):
    def get_task_context(self, task_id: int) -> ReportTaskContext | None: ...

    def get_expense_contexts(
        self, expense_ids: list[int]
    ) -> list[ReportExpenseContext]: ...

    def create_report(
        self,
        report: DiligenceReport,
        expense_ids: list[int],
        attachments: list[ReportAttachment],
    ) -> DiligenceReport: ...

    def update_report(
        self,
        report: DiligenceReport,
        expense_ids: list[int],
        attachments: list[ReportAttachment],
    ) -> DiligenceReport: ...

    def find_report(self, report_id: int) -> DiligenceReport | None: ...

    def list_pending_reports(self) -> list[DiligenceReportDetails]: ...

    def get_report_details(self, report_id: int) -> DiligenceReportDetails | None: ...

    def save_review(
        self, report: DiligenceReport, task_status: str
    ) -> DiligenceReport: ...

    def record_attachment_download(
        self, report_id: int, attachment_id: int, user_id: int
    ) -> ReportAttachment: ...


class ReportNotFoundError(LookupError):
    """A report disappeared after the client loaded it."""


class ReportConflictError(RuntimeError):
    """A report has already changed state in another request."""
