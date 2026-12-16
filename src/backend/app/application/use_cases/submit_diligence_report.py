"""Submit a diligence report for approval."""

from dataclasses import dataclass

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
)
from app.application.ports.report_attachment_storage import ReportAttachmentStorage
from app.application.use_cases.report_submission_validation import (
    SubmissaoRelatorio,
    montar_cadeia_validacao_submissao,
)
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
        # Chain of Responsibility: regras de validação da submissão (UC02).
        self.validacao = montar_cadeia_validacao_submissao(repository)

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
        self.validacao.validar(
            SubmissaoRelatorio(
                task=task, investigator_id=investigator_id, expense_ids=expense_ids
            )
        )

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
