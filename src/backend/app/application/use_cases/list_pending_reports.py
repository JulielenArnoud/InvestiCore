"""List reports awaiting the Head of Investigation's decision."""

from app.application.ports.diligence_report_repository import DiligenceReportRepository


class ListPendingReportsUseCase:
    def __init__(self, repository: DiligenceReportRepository) -> None:
        self.repository = repository

    def execute(self):
        return self.repository.list_pending_reports()
