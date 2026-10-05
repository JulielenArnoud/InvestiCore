"""Importar este pacote registra todos os modelos na Base do SQLAlchemy."""

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.access_denied_log_model import (
    AccessDeniedLogModel,
)
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.investigated_entity_model import (
    InvestigatedEntityModel,
)
from app.infrastructure.database.models.investigation_request_model import (
    InvestigationRequestModel,
)
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel

__all__ = [
    "AccessDeniedLogModel",
    "Base",
    "CaseModel",
    "ExpenseModel",
    "FieldActivityModel",
    "InvestigatedEntityModel",
    "InvestigationRequestModel",
    "InvoiceModel",
    "TaskModel",
    "UserModel",
]
