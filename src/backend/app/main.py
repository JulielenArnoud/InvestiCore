"""Ponto de entrada da API do InvestiCore."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
from app.core.config import settings
from app.core.crypto import ensure_encryption_configured
from app.core.http_security import configure_http_security
from app.example_protected_router import router as example_router
from app.forensic_extraction_router import router as forensic_extraction_router
from app.infrastructure.database.session import create_tables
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
from app.presentation.api.v1.tasks import router as api_v1_tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_encryption_configured()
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
app.include_router(example_router)
app.include_router(invoices_router, prefix="/api/v1")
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