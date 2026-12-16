"""Get report details or return the documented missing-report error."""

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
    ReportNotFoundError,
)


class GetDiligenceReportUseCase:
    def __init__(self, repository: DiligenceReportRepository) -> None:
        self.repository = repository

    def execute(self, report_id: int):
        details = self.repository.get_report_details(report_id)
        if details is None:
            raise ReportNotFoundError("Relatório não encontrado.")
        return details
