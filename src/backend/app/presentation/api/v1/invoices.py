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
    ListAllInvoicesUseCase,
    GetCaseBillingPreviewUseCase,
    GenerateInvoiceUseCase,
)
from app.application.dtos.invoice_dto import (
    InvoiceSummaryDTO,
    InvoiceDetailDTO,
    CaseBillingPreviewDTO,
    GenerateInvoiceDTO,
)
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


def get_list_all_use_case(
    repo: Annotated[InvoiceRepository, Depends(get_invoice_repo)],
) -> ListAllInvoicesUseCase:
    return ListAllInvoicesUseCase(repo)


def get_preview_use_case(
    repo: Annotated[InvoiceRepository, Depends(get_invoice_repo)],
) -> GetCaseBillingPreviewUseCase:
    return GetCaseBillingPreviewUseCase(repo)


def get_generate_use_case(
    repo: Annotated[InvoiceRepository, Depends(get_invoice_repo)],
) -> GenerateInvoiceUseCase:
    return GenerateInvoiceUseCase(repo)


@router.get(
    "/all",
    response_model=List[InvoiceSummaryDTO],
    summary="Listar todas as faturas (Back-Office)",
    description="Permite ao Analista de Back-Office consultar todas as faturas geradas.",
)
def list_all_invoices(
    use_case: Annotated[ListAllInvoicesUseCase, Depends(get_list_all_use_case)],
):
    return use_case.execute()


@router.get(
    "/preview/{case_id}",
    response_model=CaseBillingPreviewDTO,
    summary="Obter prévia de faturamento do caso (UC04)",
    description="Retorna as despesas acumuladas e horas de campo para cálculo prévio antes de gerar a fatura.",
)
def get_case_billing_preview(
    case_id: Annotated[int, Path(description="ID do caso")],
    use_case: Annotated[GetCaseBillingPreviewUseCase, Depends(get_preview_use_case)],
    hourly_rate: Annotated[Optional[float], Query(description="Taxa horária aplicada")] = 100.0,
):
    try:
        return use_case.execute(case_id=case_id, hourly_rate=hourly_rate or 100.0)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/generate",
    response_model=InvoiceSummaryDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Gerar fatura de um caso (UC04 / Issue #29)",
    description="Permite ao Back-Office Analyst gerar e consolidar uma fatura vinculada ao caso.",
)
def generate_invoice(
    dto: GenerateInvoiceDTO,
    use_case: Annotated[GenerateInvoiceUseCase, Depends(get_generate_use_case)],
):
    try:
        return use_case.execute(dto)
    except ValueError as e:
        msg = str(e)
        if "não encontrado" in msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.get(
    "/",
    dependencies=[Depends(require_role(Role.CLIENT, Role.BACKOFFICE_ANALYST))],
    response_model=List[InvoiceSummaryDTO],
    summary="Consultar faturas do cliente (UC14 / Issue #30)",
    description="Permite ao cliente consultar a listagem de suas faturas com filtro opcional de status.",
)
def list_invoices(
    client_id: Annotated[int, Query(description="ID do cliente solicitante")],
    use_case: Annotated[GetClientInvoicesUseCase, Depends(get_list_use_case)],
    payment_status: Annotated[Optional[PaymentStatus], Query(description="Filtro opcional por status")] = None,
):
    status_str = payment_status.value if payment_status else None
    return use_case.execute(client_id=client_id, status_filter=status_str)


@router.get(
    "/{invoice_id}",
    dependencies=[Depends(require_role(Role.CLIENT, Role.BACKOFFICE_ANALYST))],
    response_model=InvoiceDetailDTO,
    summary="Obter detalhes da fatura (UC14 / Issue #30)",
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
