"""Approve or return a submitted diligence report."""

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
    ReportNotFoundError,
)
from app.domain.diligence_report import DiligenceReportStatus


class ReviewDiligenceReportUseCase:
    def __init__(self, repository: DiligenceReportRepository) -> None:
        self.repository = repository

    def approve(self, report_id: int, reviewer_id: int):
        report = self._find_pending(report_id)
        report.approve(reviewer_id)
        return self.repository.save_review(report, task_status="completed")

    def request_revision(self, report_id: int, reviewer_id: int, comment: str):
        report = self._find_pending(report_id)
        report.request_revision(reviewer_id, comment)
        return self.repository.save_review(report, task_status="in_progress")

    def _find_pending(self, report_id: int):
        report = self.repository.find_report(report_id)
        if report is None:
            raise ReportNotFoundError("Relatório não encontrado.")
        if report.status is not DiligenceReportStatus.AWAITING_APPROVAL:
            raise ValueError("O relatório não está aguardando aprovação.")
        return report
