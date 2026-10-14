import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CreateExpenseDTO(BaseModel):
    """
    DTO para cadastro de nova despesa vinculada a um caso (UC07).
    """
    case_id: int = Field(..., description="ID do caso ao qual a despesa pertence")
    description: str = Field(..., min_length=1, description="Descrição da despesa")
    amount: float = Field(..., gt=0, description="Valor da despesa (deve ser maior que zero)")
    expense_date: datetime.date = Field(..., description="Data em que a despesa ocorreu")
    expense_type: str = Field("OUTROS", description="Tipo de despesa (ex: TRANSPORTE, ALIMENTACAO, HOSPEDAGEM, CARTORIO, OUTROS)")
    receipt_url: Optional[str] = Field(None, description="URL ou identificador do comprovante")


class ExpenseResponseDTO(BaseModel):
    """
    DTO de retorno de despesa registrada.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: Optional[int] = None
    description: str
    amount: float
    date: datetime.date
    expense_type: str
    receipt_url: Optional[str] = None
    invoice_id: Optional[int] = None


class CaseSummaryDTO(BaseModel):
    """
    DTO para seleção de caso na interface.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
