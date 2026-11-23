"""Authenticated billing endpoints for expense registration and invoicing."""

from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.application.ports.expense_receipt_storage import ExpenseReceiptStorage
from app.application.use_cases.generate_invoice import GenerateInvoiceUseCase
from app.application.use_cases.get_billing_preview import GetBillingPreviewUseCase
from app.application.use_cases.get_client_invoices_use_case import (
    GetClientInvoicesUseCase,
    GetInvoiceDetailUseCase,
)
from app.application.use_cases.register_expense import (
    BillingExpenseInput,
    RegisterExpenseUseCase,
)
from app.auth.dependencies import require_role
from app.core.config import settings
from app.domain.billing_strategies import TipoCobranca, criar_estrategia
from app.domain.expense import ExpenseReceipt
from app.domain.invoice import PaymentStatus
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.repositories.billing_repository import (
    SqlAlchemyBillingRepository,
)
from app.infrastructure.database.session import get_db
from app.infrastructure.storage.local_expense_receipt_storage import (
    LocalExpenseReceiptStorage,
)
from app.presentation.api.v1.schemas.billing_schema import (
    BillingCaseResponse,
    BillingPreviewResponse,
    ExpenseResponse,
    InvoiceIssueRequest,
    InvoiceResponse,
    InvoiceStatusUpdateRequest,
)

router = APIRouter(tags=["Billing"])


def _repo(db: Session) -> SqlAlchemyBillingRepository:
    return SqlAlchemyBillingRepository(db)


def _invoice_response(invoice) -> dict:
    return {
        "id": invoice.invoice_id,
        "case_id": invoice.case_id,
        "total_value": invoice.total_amount,
        "issue_date": invoice.issue_date,
        "payment_status": invoice.payment_status.value,
        "informational_hours": invoice.informational_hours,
        "expenses": [
            {
                "id": expense.expense_id,
                "case_id": expense.case_id,
                "description": expense.description,
                "amount": expense.amount,
                "date": expense.date,
                "expense_type": expense.expense_type,
                "invoice_id": expense.invoice_id,
                "receipt_filename": expense.receipt.filename if expense.receipt else None,
            }
            for expense in invoice.expenses
        ],
    }


@router.get("/cases", response_model=list[BillingCaseResponse])
def list_billing_cases(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    return [
        {"id": case.case_id, "title": case.title, "status": case.status}
        for case in _repo(db).list_cases()
    ]


@router.get("/expenses", response_model=list[ExpenseResponse])
def list_case_expenses(
    case_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    repository = _repo(db)
    if repository.get_case(case_id) is None:
        raise HTTPException(status_code=404, detail="Caso não encontrado.")
    return [
        {
            "id": item.expense_id,
            "case_id": item.case_id,
            "description": item.description,
            "amount": item.amount,
            "date": item.date,
            "expense_type": item.expense_type,
            "invoice_id": item.invoice_id,
            "receipt_filename": item.receipt.filename if item.receipt else None,
        }
        for item in repository.list_expenses(case_id)
    ]


@router.post("/expenses", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
    case_id: Annotated[int, Form()],
    description: Annotated[str, Form()],
    amount: Annotated[str, Form()],
    expense_date: Annotated[date, Form()],
    expense_type: Annotated[str, Form()],
    receipt: Annotated[UploadFile | None, File()] = None,
):
    storage: ExpenseReceiptStorage = LocalExpenseReceiptStorage(
        settings.EXPENSE_RECEIPT_DIR, settings.FIELD_ENCRYPTION_KEY
    )
    receipt_data = None
    if receipt is not None:
        content = await receipt.read(25 * 1024 * 1024 + 1)
        try:
            stored = storage.save(receipt.filename or "comprovante", receipt.content_type or "", content)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        receipt_data = ExpenseReceipt(
            storage_key=stored.storage_key,
            filename=stored.filename,
            content_type=stored.content_type,
            size_bytes=stored.size_bytes,
            checksum=stored.checksum,
        )
    try:
        from decimal import Decimal, InvalidOperation

        expense = RegisterExpenseUseCase(_repo(db)).execute(
            BillingExpenseInput(
                case_id=case_id,
                description=description,
                amount=Decimal(amount),
                expense_date=expense_date,
                expense_type=expense_type,
                receipt=receipt_data,
            )
        )
    except Exception as error:
        if receipt_data:
            storage.delete(receipt_data.storage_key)
        if isinstance(error, (InvalidOperation, ValueError, LookupError)):
            code = 404 if isinstance(error, LookupError) else 422
            raise HTTPException(status_code=code, detail=str(error)) from error
        raise
    return {
        "id": expense.expense_id,
        "case_id": expense.case_id,
        "description": expense.description,
        "amount": expense.amount,
        "date": expense.date,
        "expense_type": expense.expense_type,
        "invoice_id": expense.invoice_id,
        "receipt_filename": expense.receipt.filename if expense.receipt else None,
    }


@router.get("/billing/cases/{case_id}/preview", response_model=BillingPreviewResponse)
def billing_preview(
    case_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
    billing_type: TipoCobranca = TipoCobranca.INTEGRAL,
):
    try:
        preview = GetBillingPreviewUseCase(_repo(db)).execute(
            case_id, criar_estrategia(billing_type)
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {
        "case_id": preview.case_id,
        "expenses": [
            {
                "id": item.expense_id,
                "case_id": item.case_id,
                "description": item.description,
                "amount": item.amount,
                "date": item.date,
                "expense_type": item.expense_type,
                "invoice_id": item.invoice_id,
                "receipt_filename": item.receipt.filename if item.receipt else None,
            }
            for item in preview.expenses
        ],
        "expense_total": preview.expense_total,
        "informational_hours": preview.informational_hours,
        "billing_type": billing_type,
        "billing_total": preview.billing_total,
    }


@router.post("/invoices", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def issue_invoice(
    payload: Annotated[InvoiceIssueRequest, Body()],
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    try:
        invoice = GenerateInvoiceUseCase(_repo(db)).execute(
            payload.case_id,
            datetime.now(UTC).date(),
            criar_estrategia(payload.billing_type),
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return _invoice_response(invoice)


@router.get("/invoices", response_model=list[InvoiceResponse])
def list_client_invoices(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[UserModel, Depends(require_role(Role.CLIENT))],
    payment_status: PaymentStatus | None = None,
):
    invoices = GetClientInvoicesUseCase(_repo(db)).execute(user.id, payment_status)
    return [_invoice_response(invoice) for invoice in invoices]


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
def get_client_invoice(
    invoice_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[UserModel, Depends(require_role(Role.CLIENT))],
):
    invoice = GetInvoiceDetailUseCase(_repo(db)).execute(invoice_id, user.id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Fatura não encontrada.")
    return _invoice_response(invoice)


@router.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    repository = _repo(db)
    expense = repository.get_expense(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Despesa não encontrada.")
    try:
        _, storage_key = repository.delete_expense(expense_id)
        if storage_key:
            storage = LocalExpenseReceiptStorage(
                settings.EXPENSE_RECEIPT_DIR, settings.FIELD_ENCRYPTION_KEY
            )
            try:
                storage.delete(storage_key)
            except Exception:
                pass
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"message": "Despesa excluída com sucesso."}


@router.patch("/invoices/{invoice_id}/status", response_model=InvoiceResponse)
def update_invoice_status(
    invoice_id: int,
    payload: Annotated[InvoiceStatusUpdateRequest, Body()],
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    repository = _repo(db)
    try:
        updated = repository.update_invoice_status(
            invoice_id, PaymentStatus(payload.payment_status)
        )
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return _invoice_response(updated)


@router.post("/invoices/{invoice_id}/pay", response_model=InvoiceResponse)
def pay_client_invoice(
    invoice_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[UserModel, Depends(require_role(Role.CLIENT))],
):
    repository = _repo(db)
    invoice = repository.get_client_invoice(invoice_id, user.id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Fatura não encontrada.")
    if invoice.payment_status == PaymentStatus.PAID:
        return _invoice_response(invoice)
    updated = repository.update_invoice_status(invoice_id, PaymentStatus.PAID)
    return _invoice_response(updated)


@router.get("/billing/cases/{case_id}/invoices", response_model=list[InvoiceResponse])
def list_case_invoices(
    case_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    repository = _repo(db)
    if repository.get_case(case_id) is None:
        raise HTTPException(status_code=404, detail="Caso não encontrado.")
    return [_invoice_response(inv) for inv in repository.list_case_invoices(case_id)]


@router.get("/expenses/{expense_id}/receipt")
def download_expense_receipt(
    expense_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[UserModel, Depends(require_role(Role.BACKOFFICE_ANALYST))],
):
    repository = _repo(db)
    expense = repository.get_expense(expense_id)
    if expense is None or expense.receipt is None:
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.")
    storage = LocalExpenseReceiptStorage(
        settings.EXPENSE_RECEIPT_DIR, settings.FIELD_ENCRYPTION_KEY
    )
    try:
        content = storage.read(expense.receipt.storage_key)
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.") from error
    return Response(
        content=content,
        media_type=expense.receipt.content_type,
        headers={"Content-Disposition": f'attachment; filename="{expense.receipt.filename}"'},
    )


@router.get("/invoices/{invoice_id}/expenses/{expense_id}/receipt")
def download_client_expense_receipt(
    invoice_id: int,
    expense_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[UserModel, Depends(require_role(Role.CLIENT))],
):
    repository = _repo(db)
    invoice = repository.get_client_invoice(invoice_id, user.id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Fatura não encontrada.")
    expense = repository.get_expense(expense_id)
    if expense is None or expense.invoice_id != invoice_id or expense.receipt is None:
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.")
    storage = LocalExpenseReceiptStorage(
        settings.EXPENSE_RECEIPT_DIR, settings.FIELD_ENCRYPTION_KEY
    )
    try:
        content = storage.read(expense.receipt.storage_key)
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.") from error
    return Response(
        content=content,
        media_type=expense.receipt.content_type,
        headers={"Content-Disposition": f'attachment; filename="{expense.receipt.filename}"'},
    )
