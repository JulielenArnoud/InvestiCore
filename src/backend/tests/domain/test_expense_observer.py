"""Tests demonstrating and verifying the Observer Pattern for Expense creation."""

from datetime import date
from decimal import Decimal
import unittest

from app.application.ports.billing_repository import BillingCase
from app.application.use_cases.register_expense import (
    BillingExpenseInput,
    RegisterExpenseUseCase,
)
from app.domain.expense import Expense
from app.domain.expense_events import (
    AuditLogExpenseObserver,
    ExpenseCreatedEvent,
    ExpenseEventPublisher,
    HighValueExpenseAlertObserver,
)


class InMemoryBillingRepository:
    def __init__(self) -> None:
        self.cases = {1: BillingCase(1, "Caso Alfa", "OPEN", 10)}
        self.expenses: list[Expense] = []

    def get_case(self, case_id: int):
        return self.cases.get(case_id)

    def save_expense(self, expense: Expense) -> Expense:
        saved = Expense(
            expense_id=len(self.expenses) + 1,
            case_id=expense.case_id,
            description=expense.description,
            amount=expense.amount,
            date=expense.date,
            expense_type=expense.expense_type,
            receipt=expense.receipt,
        )
        self.expenses.append(saved)
        return saved


def test_observer_notifies_audit_and_compliance():
    # 1. Configura os observadores e o Publicador (Subject)
    publisher = ExpenseEventPublisher()
    audit_observer = AuditLogExpenseObserver()
    compliance_observer = HighValueExpenseAlertObserver(threshold=Decimal("500.00"))

    publisher.attach(audit_observer)
    publisher.attach(compliance_observer)

    repo = InMemoryBillingRepository()
    use_case = RegisterExpenseUseCase(repository=repo, publisher=publisher)

    # 2. Registra despesa de baixo valor (R$ 150.00)
    use_case.execute(
        BillingExpenseInput(
            case_id=1,
            description="Almoço com testemunha",
            amount=Decimal("150.00"),
            expense_date=date(2026, 11, 16),
            expense_type="ALIMENTACAO",
        )
    )

    # Auditoria deve registrar, mas compliance não deve alertar
    assert len(audit_observer.logs) == 1
    assert "Almoço com testemunha" in audit_observer.logs[0]
    assert len(compliance_observer.alerts) == 0

    # 3. Registra despesa de alto valor (R$ 1.200.00)
    use_case.execute(
        BillingExpenseInput(
            case_id=1,
            description="Perícia Técnica Especializada",
            amount=Decimal("1200.00"),
            expense_date=date(2026, 11, 16),
            expense_type="SERVICOS",
        )
    )

    # Agora ambos devem ter sido notificados
    assert len(audit_observer.logs) == 2
    assert len(compliance_observer.alerts) == 1
    assert "Perícia Técnica" in audit_observer.logs[1]
    assert "R$ 1200.00" in compliance_observer.alerts[0]


def test_observer_detach():
    publisher = ExpenseEventPublisher()
    audit_observer = AuditLogExpenseObserver()
    publisher.attach(audit_observer)

    # Remove o observador
    publisher.detach(audit_observer)

    repo = InMemoryBillingRepository()
    use_case = RegisterExpenseUseCase(repository=repo, publisher=publisher)

    use_case.execute(
        BillingExpenseInput(
            case_id=1,
            description="Estacionamento",
            amount=Decimal("20.00"),
            expense_date=date(2026, 11, 16),
            expense_type="TRANSPORTE",
        )
    )

    # Não deve ter recebido notificações após o detach
    assert len(audit_observer.logs) == 0
