"""Importing this package registers all models in the SQLAlchemy Base."""

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.access_denied_log_model import (
    AccessDeniedLogModel,
)
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.diligence_report_model import (
    DiligenceReportExpenseModel,
    DiligenceReportModel,
)
from app.infrastructure.database.models.dossier_model import DossierModel
from app.infrastructure.database.models.evidence_model import (
    AuditLogModel,
    EvidenceModel,
)
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.investigated_entity_model import (
    InvestigatedEntityModel,
)
from app.infrastructure.database.models.investigation_request_model import (
    InvestigationRequestModel,
)
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.report_access_model import ReportAccessModel
from app.infrastructure.database.models.report_attachment_model import (
    ReportAttachmentModel,
)
from app.infrastructure.database.models.report_review_model import ReportReviewModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel

__all__ = [
    "AccessDeniedLogModel",
    "AuditLogModel",
    "Base",
    "CaseModel",
    "DiligenceReportExpenseModel",
    "DiligenceReportModel",
    "DossierModel",
    "EvidenceModel",
    "ExpenseModel",
    "FieldActivityModel",
    "InvestigatedEntityModel",
    "InvestigationRequestModel",
    "InvoiceModel",
    "ReportAccessModel",
    "ReportAttachmentModel",
    "ReportReviewModel",
    "TaskModel",
    "UserModel",
]