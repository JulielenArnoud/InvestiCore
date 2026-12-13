from datetime import date
from decimal import Decimal

import pytest

from app.application.use_cases.generate_invoice import GenerateInvoiceUseCase
from app.application.use_cases.get_billing_preview import GetBillingPreviewUseCase
from app.application.use_cases.register_expense import (
    BillingExpenseInput,
    RegisterExpenseUseCase,
)
from app.domain.billing_strategies import (
    CobrancaComTaxaAdministrativa,
    CobrancaIntegral,
    CobrancaPorTipo,
    TipoCobranca,
    criar_estrategia,
)
from app.domain.expense import Expense
from app.domain.invoice import Invoice, PaymentStatus


class FakeBillingRepository:
    def __init__(self):
        self.cases = {1: ("Case A", "OPEN", 101)}
        self.expenses = []
        self.hours = Decimal("3.5")
        self.issued_invoices = []

    def list_cases(self):
        return [
            {"case_id": case_id, "title": title, "status": status, "client_id": client_id}
            for case_id, (title, status, client_id) in self.cases.items()
        ]

    def get_case(self, case_id):
        details = self.cases.get(case_id)
        if details is None:
            return None
        return {
            "case_id": case_id,
            "title": details[0],
            "status": details[1],
            "client_id": details[2],
        }

    def list_expenses(self, case_id):
        return [expense for expense in self.expenses if expense.case_id == case_id]

    def save_expense(self, expense):
        expense.expense_id = len(self.expenses) + 1
        self.expenses.append(expense)
        return expense

    def get_unbilled_expenses(self, case_id):
        return [
            expense
            for expense in self.list_expenses(case_id)
            if expense.invoice_id is None
        ]

    def get_case_hours(self, case_id):
        return self.hours

    def issue_invoice(self, case_id, issue_date, strategy=None):
        pending = self.get_unbilled_expenses(case_id)
        if not pending:
            raise ValueError("O caso não possui despesas pendentes.")
        strategy = strategy or CobrancaIntegral()
        total = sum((strategy.calcular(expense) for expense in pending), Decimal("0.00"))
        invoice = Invoice(
            invoice_id=len(self.issued_invoices) + 1,
            case_id=case_id,
            total_amount=total,
            issue_date=issue_date,
            payment_status=PaymentStatus.PENDING,
            informational_hours=self.hours,
            expenses=pending,
        )
        for expense in pending:
            expense.invoice_id = invoice.invoice_id
            expense.consolidar()
        self.issued_invoices.append(invoice)
        return invoice

    def list_client_invoices(self, client_id):
        return [invoice for invoice in self.issued_invoices if client_id == 101]

    def get_client_invoice(self, invoice_id, client_id):
        if client_id != 101:
            return None
        return next(
            (invoice for invoice in self.issued_invoices if invoice.invoice_id == invoice_id),
            None,
        )

    def get_expense(self, expense_id):
        return next(
            (expense for expense in self.expenses if expense.expense_id == expense_id),
            None,
        )


def test_register_expense_rejects_nonpositive_or_subcent_amount():
    repository = FakeBillingRepository()
    use_case = RegisterExpenseUseCase(repository)

    for amount in (Decimal(0), Decimal(-1), Decimal("1.001")):
        with pytest.raises(ValueError):
            use_case.execute(
                BillingExpenseInput(
                    case_id=1,
                    description="Combustível",
                    amount=amount,
                    expense_date=date(2026, 10, 5),
                    expense_type="TRANSPORTE",
                )
            )

    assert repository.expenses == []


def test_preview_keeps_hours_out_of_total():
    repository = FakeBillingRepository()
    repository.save_expense(
        Expense(1, "Combustível", Decimal("12.35"), date(2026, 10, 5), case_id=1)
    )
    repository.save_expense(
        Expense(2, "Pedágio", Decimal("7.65"), date(2026, 10, 5), case_id=1)
    )

    preview = GetBillingPreviewUseCase(repository).execute(1)

    assert preview.expense_total == Decimal("20.00")
    assert preview.informational_hours == Decimal("3.5")


def test_generate_invoice_rejects_case_without_unbilled_expenses():
    repository = FakeBillingRepository()

    with pytest.raises(ValueError, match="despesas pendentes"):
        GenerateInvoiceUseCase(repository).execute(1, date(2026, 10, 5))

    assert repository.issued_invoices == []


def test_generate_invoice_associates_pending_expenses_once():
    repository = FakeBillingRepository()
    first = repository.save_expense(
        Expense(1, "Combustível", Decimal("12.35"), date(2026, 10, 5), case_id=1)
    )
    second = repository.save_expense(
        Expense(2, "Pedágio", Decimal("7.65"), date(2026, 10, 5), case_id=1)
    )

    invoice = GenerateInvoiceUseCase(repository).execute(1, date(2026, 10, 5))
    preview_after = GetBillingPreviewUseCase(repository).execute(1)

    assert invoice.total_amount == Decimal("20.00")
    assert invoice.informational_hours == Decimal("3.5")
    assert [expense.invoice_id for expense in invoice.expenses] == [invoice.invoice_id] * 2
    assert first.is_consolidated and second.is_consolidated
    assert preview_after.expenses == []


def _repository_with_transport_and_food():
    repository = FakeBillingRepository()
    repository.save_expense(
        Expense(1, "Combustível", Decimal("100.00"), date(2026, 10, 5),
                expense_type="TRANSPORTE", case_id=1)
    )
    repository.save_expense(
        Expense(2, "Almoço", Decimal("50.00"), date(2026, 10, 5),
                expense_type="ALIMENTACAO", case_id=1)
    )
    return repository


def test_preview_shows_billing_total_for_chosen_strategy():
    repository = _repository_with_transport_and_food()

    preview = GetBillingPreviewUseCase(repository).execute(
        1, criar_estrategia(TipoCobranca.POR_TIPO)
    )

    assert preview.expense_total == Decimal("150.00")
    assert preview.billing_total == Decimal("170.00")  # 100 * 1.20 + 50


def test_preview_without_strategy_charges_full_amount():
    repository = _repository_with_transport_and_food()

    preview = GetBillingPreviewUseCase(repository).execute(1)

    assert preview.billing_total == preview.expense_total == Decimal("150.00")


def test_generate_invoice_applies_chosen_strategy():
    repository = _repository_with_transport_and_food()

    invoice = GenerateInvoiceUseCase(repository).execute(
        1, date(2026, 10, 5), CobrancaComTaxaAdministrativa("0.10")
    )

    assert invoice.total_amount == Decimal("165.00")
    assert [expense.amount for expense in invoice.expenses] == [
        Decimal("100.00"),
        Decimal("50.00"),
    ]


def test_criar_estrategia_maps_each_billing_type():
    assert isinstance(criar_estrategia("INTEGRAL"), CobrancaIntegral)
    assert isinstance(
        criar_estrategia(TipoCobranca.TAXA_ADMINISTRATIVA), CobrancaComTaxaAdministrativa
    )
    assert isinstance(criar_estrategia(TipoCobranca.POR_TIPO), CobrancaPorTipo)
    with pytest.raises(ValueError):
        criar_estrategia("DESCONHECIDO")
