"""Submit a diligence report for approval."""

from dataclasses import dataclass

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
    ReportAttachment,
    ReportTaskContext,
)
from app.application.ports.report_attachment_storage import ReportAttachmentStorage
from app.domain.diligence_report import DiligenceReport


@dataclass(frozen=True)
class ReportUpload:
    filename: str
    content_type: str
    content: bytes


class SubmitDiligenceReportUseCase:
    def __init__(
        self,
        repository: DiligenceReportRepository,
        storage: ReportAttachmentStorage,
    ) -> None:
        self.repository = repository
        self.storage = storage

    def execute(
        self,
        *,
        task_id: int,
        investigator_id: int,
        content: str,
        expense_ids: list[int],
        uploads: list[ReportUpload],
    ) -> DiligenceReport:
        task = self.repository.get_task_context(task_id)
        self._validate_task(task, investigator_id)
        self._validate_expenses(task, expense_ids)

        report = DiligenceReport(
            task_id=task.task_id,
            investigator_id=investigator_id,
            content=content,
            expense_ids=list(expense_ids),
        )
        saved_attachments = self._save_uploads(uploads)
        report.attachments = [attachment.to_domain() for attachment in saved_attachments]
        try:
            return self.repository.create_report(report, expense_ids, report.attachments)
        except Exception:
            self._cleanup(saved_attachments)
            raise

    @staticmethod
    def _validate_task(task: ReportTaskContext | None, investigator_id: int) -> None:
        if task is None:
            raise LookupError("Tarefa não encontrada.")
        if task.investigator_id != investigator_id:
            raise PermissionError("A tarefa não pertence a este investigador.")
        if task.status != "in_progress":
            raise ValueError("Somente tarefas em andamento podem ser submetidas.")

    def _validate_expenses(self, task: ReportTaskContext, expense_ids: list[int]) -> None:
        if len(expense_ids) != len(set(expense_ids)):
            raise ValueError("A lista contém despesas duplicadas.")
        if not expense_ids:
            return
        expenses = self.repository.get_expense_contexts(expense_ids)
        if len(expenses) != len(expense_ids) or any(
            expense.case_id != task.case_id for expense in expenses
        ):
            raise ValueError("Existe despesa inválida ou vinculada a outro caso.")

    def _save_uploads(self, uploads: list[ReportUpload]):
        saved = []
        try:
            for upload in uploads:
                saved.append(
                    self.storage.save(
                        None, upload.filename, upload.content_type, upload.content
                    )
                )
        except Exception:
            self._cleanup(saved)
            raise
        return saved

    def _cleanup(self, attachments) -> None:
        for attachment in attachments:
            self.storage.delete(attachment.storage_key)
