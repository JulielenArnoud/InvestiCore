from datetime import date
from typing import List, Optional
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.repositories.invoice_repository import InvoiceRepository
from app.application.dtos.invoice_dto import (
    GenerateInvoiceDTO,
    CaseBillingPreviewDTO,
    ExpenseItemDTO,
)
from app.domain.invoice import Invoice, PaymentStatus


class GetClientInvoicesUseCase:
    """
    UC14 – Consultar Faturas (Listagem com filtros)
    Permite ao cliente visualizar a lista de faturas relacionadas aos seus serviços prestados.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(
        self, client_id: int, status_filter: Optional[str] = None
    ) -> List[InvoiceModel]:
        return self.invoice_repository.get_by_client_id(
            client_id=client_id, status=status_filter
        )


class GetInvoiceDetailUseCase:
    """
    UC14 – Consultar Faturas (Detalhe)
    Permite ao cliente visualizar todos os detalhes de uma fatura específica,
    incluindo suas despesas consolidadas, garantindo validação de acesso.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(self, invoice_id: int, client_id: int) -> Optional[InvoiceModel]:
        return self.invoice_repository.get_by_id_and_client(
            invoice_id=invoice_id, client_id=client_id
        )


class ListAllInvoicesUseCase:
    """
    Lista todas as faturas geradas no sistema (visão administrativa para o Back-Office Analyst).
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(self) -> List[InvoiceModel]:
        return self.invoice_repository.list_all()


class GetCaseBillingPreviewUseCase:
    """
    UC04 – Coleta os dados financeiros do caso (despesas e horas) para prévia antes de faturar.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(self, case_id: int, hourly_rate: float = 100.0) -> CaseBillingPreviewDTO:
        case, unbilled_expenses, total_hours = self.invoice_repository.get_unbilled_case_data(case_id)
        if not case:
            raise ValueError(f"Caso com ID {case_id} não encontrado.")

        expenses_dto = [
            ExpenseItemDTO(
                id=exp.id,
                description=exp.description,
                amount=exp.amount,
                date=exp.date,
                expense_type=exp.expense_type,
            )
            for exp in unbilled_expenses
        ]
        expenses_total = sum(exp.amount for exp in unbilled_expenses)
        services_total = total_hours * hourly_rate
        total_calculated = expenses_total + services_total

        return CaseBillingPreviewDTO(
            case_id=case.id,
            case_title=case.title,
            client_id=case.client_id,
            unbilled_expenses=expenses_dto,
            total_expenses_amount=round(expenses_total, 2),
            total_field_hours=round(total_hours, 2),
            suggested_hourly_rate=hourly_rate,
            calculated_total=round(total_calculated, 2),
        )


class GenerateInvoiceUseCase:
    """
    UC04 – Gerar Faturas (Issue #29)
    Consolida as despesas registradas e gera a fatura vinculada ao caso.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(self, dto: GenerateInvoiceDTO) -> InvoiceModel:
        case, unbilled_expenses, total_hours = self.invoice_repository.get_unbilled_case_data(dto.case_id)
        if not case:
            raise ValueError(f"Caso com ID {dto.case_id} não encontrado.")

        # Validação de dados suficientes: deve haver despesas ou horas trabalhadas, ou ajuste manual
        expenses_total = sum(exp.amount for exp in unbilled_expenses)
        hourly_rate = dto.hourly_rate if dto.hourly_rate is not None else 100.0
        calculated_total = expenses_total + (total_hours * hourly_rate)

        final_amount = dto.custom_amount if dto.custom_amount is not None else calculated_total

        if final_amount <= 0:
            raise ValueError(
                "Não é possível gerar fatura com valor zerado. Registre despesas ou informe um valor manualmente."
            )

        issue_date = dto.issue_date or date.today()

        # Instancia modelo de persistência
        invoice_model = InvoiceModel(
            case_id=case.id,
            total_value=round(final_amount, 2),
            issue_date=issue_date,
            payment_status=PaymentStatus.PENDING,
        )

        return self.invoice_repository.save_invoice(invoice_model, expenses_to_link=unbilled_expenses)
