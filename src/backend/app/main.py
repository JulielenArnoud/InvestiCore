"""Entry point of the InvestiCore API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
from app.core.config import ensure_secret_key_is_safe, settings
from app.core.crypto import ensure_encryption_configured
from app.core.http_security import configure_http_security
from app.infrastructure.database.session import create_tables
from app.presentation.api.v1.dossiers import router as dossiers_router
from app.presentation.api.v1.evidences import router as evidences_router
from app.presentation.api.v1.forensic_extractions import (
    router as forensic_extractions_router,
)
from app.presentation.api.v1.investigated_entities import (
    router as investigated_entities_router,
)
from app.presentation.api.v1.investigation_requests import (
    router as investigation_requests_router,
)
from app.presentation.api.v1.task_assignments import router as task_assignments_router
from app.presentation.api.v1.invoices import router as invoices_router
from app.presentation.api.v1.reports import router as diligence_reports_router
from app.presentation.api.v1.tasks import router as api_v1_tasks_router
from app.presentation.api.v1.expenses import router as expenses_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_encryption_configured()
    ensure_secret_key_is_safe()
    create_tables()
    yield


app = FastAPI(
    title="InvestiCore API",
    description="Backend para o sistema InvestiCore - Gestão de Investigações Corporativas",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    # Origens do servidor de desenvolvimento do Vite (portas 5173 e 5174).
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

configure_http_security(app, settings.ENFORCE_HTTPS)

app.include_router(auth_router)
app.include_router(invoices_router, prefix="/api/v1")
app.include_router(diligence_reports_router, prefix="/api/v1")
app.include_router(api_v1_tasks_router, prefix="/api/v1")
app.include_router(expenses_router, prefix="/api/v1")
app.include_router(investigation_requests_router, prefix="/api/v1")
app.include_router(dossiers_router, prefix="/api/v1")
app.include_router(investigated_entities_router, prefix="/api/v1")
app.include_router(evidences_router, prefix="/api/v1")
app.include_router(task_assignments_router, prefix="/api/v1")
app.include_router(forensic_extractions_router, prefix="/api/v1")


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok", "app": "InvestiCore API"}