from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_invoice_repository import InvoiceRepository
from app.application.use_cases.get_client_invoices_use_case import (
    GetClientInvoicesUseCase,
    GetInvoiceDetailUseCase,
)
from app.application.dtos.invoice_dto import InvoiceSummaryDTO, InvoiceDetailDTO
from app.domain.invoice import PaymentStatus

router = APIRouter(prefix="/invoices", tags=["Invoices"])


def get_invoice_repo(db: Annotated[Session, Depends(get_db)]) -> InvoiceRepository:
    return InvoiceRepository(db)


def get_list_use_case(
    repo: Annotated[InvoiceRepository, Depends(get_invoice_repo)],
) -> GetClientInvoicesUseCase:
    return GetClientInvoicesUseCase(repo)


def get_detail_use_case(
    repo: Annotated[InvoiceRepository, Depends(get_invoice_repo)],
) -> GetInvoiceDetailUseCase:
    return GetInvoiceDetailUseCase(repo)


@router.get(
    "/",
    dependencies=[Depends(require_role(Role.CLIENT, Role.BACKOFFICE_ANALYST))],
    response_model=List[InvoiceSummaryDTO],
    summary="Consultar faturas do cliente (UC14)",
    description="Permite ao cliente consultar a listagem de suas faturas com filtro opcional de status.",
)
def list_invoices(
    client_id: Annotated[int, Query(description="ID do cliente (futuramente obtido via autenticação/JWT)")],
    use_case: Annotated[GetClientInvoicesUseCase, Depends(get_list_use_case)],
    payment_status: Annotated[Optional[PaymentStatus], Query(description="Filtro opcional por status")] = None,
):
    status_str = payment_status.value if payment_status else None
    return use_case.execute(client_id=client_id, status_filter=status_str)


@router.get(
    "/{invoice_id}",
    dependencies=[Depends(require_role(Role.CLIENT, Role.BACKOFFICE_ANALYST))],
    response_model=InvoiceDetailDTO,
    summary="Obter detalhes da fatura (UC14)",
    description="Exibe os detalhes da fatura selecionada, incluindo a lista de despesas consolidadas.",
)
def get_invoice(
    invoice_id: Annotated[int, Path(description="ID da fatura")],
    client_id: Annotated[int, Query(description="ID do cliente solicitante para validação de acesso")],
    use_case: Annotated[GetInvoiceDetailUseCase, Depends(get_detail_use_case)],
):
    invoice = use_case.execute(invoice_id=invoice_id, client_id=client_id)
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fatura não encontrada ou acesso não autorizado para este cliente.",
        )
    return invoice
