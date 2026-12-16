"""Use case for atomically invoicing all unbilled expenses of a case."""

from datetime import date

from app.application.ports.billing_repository import BillingRepository
from app.domain.billing_strategies import BillingStrategy, CobrancaIntegral
from app.domain.invoice import Invoice


class GenerateInvoiceUseCase:
    def __init__(self, repository: BillingRepository) -> None:
        self.repository = repository

    def execute(
        self,
        case_id: int,
        issue_date: date,
        strategy: BillingStrategy | None = None,
    ) -> Invoice:
        if self.repository.get_case(case_id) is None:
            raise LookupError("Caso não encontrado.")
        if not self.repository.get_unbilled_expenses(case_id):
            raise ValueError("O caso não possui despesas pendentes.")
        return self.repository.issue_invoice(
            case_id, issue_date, strategy or CobrancaIntegral()
        )
