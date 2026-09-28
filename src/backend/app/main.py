"""Ponto de entrada da API do InvestiCore."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
from app.db import init_db
from app.example_protected_router import router as example_router
from app.forensic_extraction_router import router as forensic_extraction_router
from app.infrastructure.database.base import Base
from app.infrastructure.database.session import engine
from app.infrastructure.database.models.case_model import CaseModel  # noqa: F401
from app.infrastructure.database.models.invoice_model import InvoiceModel  # noqa: F401
from app.infrastructure.database.models.expense_model import ExpenseModel  # noqa: F401
from app.infrastructure.database.models.task_model import TaskModel  # noqa: F401
from app.infrastructure.database.models.field_activity_model import FieldActivityModel  # noqa: F401
from app.infrastructure.database.models.diligence_report_model import DiligenceReportModel  # noqa: F401
from app.infrastructure.database.models.report_attachment_model import ReportAttachmentModel  # noqa: F401
from app.infrastructure.database.models.report_review_model import ReportReviewModel  # noqa: F401
from app.infrastructure.database.models.report_access_model import ReportAccessModel  # noqa: F401
from app.interface.api.routers.dossies import router as dossies_router
from app.interface.api.routers.evidences import router as evidences_router
from app.interface.api.routers.investigated_entities import (
    router as investigated_entities_router,
)
from app.interface.api.routers.investigation_requests import (
    router as investigation_requests_router,
)
from app.interface.api.routers.tasks import router as legacy_tasks_router
from app.investigator_router import router as investigator_router
from app.presentation.api.v1.invoices import router as invoices_router
from app.presentation.api.v1.reports import router as diligence_reports_router
from app.presentation.api.v1.tasks import router as api_v1_tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    init_db()
    yield


app = FastAPI(
    title="InvestiCore API",
    description="Backend para o sistema InvestiCore - Gestão de Investigações Corporativas",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(example_router)
app.include_router(invoices_router, prefix="/api/v1")
app.include_router(diligence_reports_router, prefix="/api/v1")
app.include_router(api_v1_tasks_router, prefix="/api/v1")
app.include_router(investigation_requests_router)
app.include_router(dossies_router)
app.include_router(investigated_entities_router)
app.include_router(evidences_router)
app.include_router(legacy_tasks_router)
app.include_router(forensic_extraction_router)
app.include_router(investigator_router)


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok", "app": "InvestiCore API"}
