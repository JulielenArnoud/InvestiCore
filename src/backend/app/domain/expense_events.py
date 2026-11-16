"""Domain events and Observer pattern definitions for Expenses."""

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol


def _utc_now() -> datetime:
    return datetime.now(UTC)


# =============================================================================
# EVENTO (O "O que aconteceu?")
# =============================================================================
@dataclass(frozen=True)
class ExpenseCreatedEvent:
    """
    Evento disparado quando uma despesa é registrada com sucesso no sistema.
    É imutável (frozen) para garantir que nenhum observador altere o evento.
    """
    expense_id: int | None
    case_id: int
    amount: Decimal
    description: str
    expense_type: str
    occurred_at: datetime = _utc_now()


# =============================================================================
# INTERFACE DO OBSERVADOR (Subscriber / Observer Protocol)
# =============================================================================
class ExpenseObserver(Protocol):
    """
    Contrato que qualquer classe deve implementar para 'ouvir' eventos de despesa.
    Basta implementar o método update(event).
    """

    def update(self, event: ExpenseCreatedEvent) -> None:
        ...


# =============================================================================
# PUBLICADOR / ASSUNTO (Subject / Event Publisher)
# =============================================================================
class ExpenseEventPublisher:
    """
    Gerencia a lista de observadores e notifica a todos quando um evento acontece.
    Ele não sabe o que cada observador faz (se envia e-mail, grava log, etc).
    """

    def __init__(self) -> None:
        self._observers: list[ExpenseObserver] = []

    def attach(self, observer: ExpenseObserver) -> None:
        """Adiciona um novo observador à lista de inscritos."""
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: ExpenseObserver) -> None:
        """Remove um observador da lista."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: ExpenseCreatedEvent) -> None:
        """Avisa todos os observadores inscritos sobre o evento."""
        for observer in self._observers:
            observer.update(event)


# =============================================================================
# EXEMPLOS DE OBSERVADORES CONCRETOS (Para fins didáticos e extensibilidade)
# =============================================================================
class AuditLogExpenseObserver:
    """
    Observador responsável por registrar auditoria sempre que uma despesa é criada.
    """

    def __init__(self) -> None:
        self.logs: list[str] = []

    def update(self, event: ExpenseCreatedEvent) -> None:
        message = (
            f"[AUDITORIA] Despesa '{event.description}' de R$ {event.amount} "
            f"registrada no Caso #{event.case_id} em {event.occurred_at.isoformat()}."
        )
        self.logs.append(message)


class HighValueExpenseAlertObserver:
    """
    Observador de conformidade/compliance: alerta quando uma despesa ultrapassa um teto.
    """

    def __init__(self, threshold: Decimal = Decimal("1000.00")) -> None:
        self.threshold = threshold
        self.alerts: list[str] = []

    def update(self, event: ExpenseCreatedEvent) -> None:
        if event.amount >= self.threshold:
            alert = (
                f"[ALERTA COMPLIANCE] Despesa de alto valor detectada: "
                f"R$ {event.amount} no Caso #{event.case_id} (Tipo: {event.expense_type})."
            )
            self.alerts.append(alert)
