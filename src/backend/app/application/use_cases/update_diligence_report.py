"""Edit and resubmit a report that was returned for revision."""

from copy import deepcopy

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
    ReportNotFoundError,
)
from app.application.ports.report_attachment_storage import ReportAttachmentStorage
from app.application.use_cases.report_submission_validation import SubmissaoRelatorio
from app.application.use_cases.submit_diligence_report import (
    ReportUpload,
    SubmitDiligenceReportUseCase,
)
from app.domain.diligence_report import DiligenceReportStatus


class UpdateDiligenceReportUseCase:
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
        report_id: int,
        investigator_id: int,
        content: str,
        expense_ids: list[int],
        uploads: list[ReportUpload],
    ):
        original = self.repository.find_report(report_id)
        if original is None:
            raise ReportNotFoundError("Relatório não encontrado.")
        if original.investigator_id != investigator_id:
            raise PermissionError("O relatório não pertence a este investigador.")
        if original.status is not DiligenceReportStatus.NEEDS_REVISION:
            raise ValueError("Somente relatórios em revisão podem ser atualizados.")

        task = self.repository.get_task_context(original.task_id)
        helper = SubmitDiligenceReportUseCase(self.repository, self.storage)
        # Mesma cadeia de responsabilidade usada na submissão (UC02).
        helper.validacao.validar(
            SubmissaoRelatorio(
                task=task, investigator_id=investigator_id, expense_ids=expense_ids
            )
        )

        report = deepcopy(original)
        report.resubmit(content)
        stored_attachments = helper._save_uploads(uploads)
        new_attachments = [attachment.to_domain() for attachment in stored_attachments]
        report.attachments.extend(new_attachments)
        report.expense_ids = list(expense_ids)
        try:
            return self.repository.update_report(
                report, expense_ids, new_attachments
            )
        except Exception:
            helper._cleanup(stored_attachments)
            raise
