from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
from app.db import init_db
from app.example_protected_router import router as example_router
from app.infrastructure.database.base import Base
from app.infrastructure.database.session import engine
# Importar models para registro de tabelas no metadata do SQLAlchemy
from app.infrastructure.database.models.case_model import CaseModel  # noqa: F401
from app.infrastructure.database.models.invoice_model import InvoiceModel  # noqa: F401
from app.infrastructure.database.models.expense_model import ExpenseModel  # noqa: F401
from app.infrastructure.database.models.task_model import TaskModel  # noqa: F401
from app.infrastructure.database.models.field_activity_model import FieldActivityModel  # noqa: F401

from app.presentation.api.v1.invoices import router as invoices_router
from app.presentation.api.v1.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Criação das tabelas do banco de dados na inicialização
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

# Registro das rotas
app.include_router(auth_router)
app.include_router(example_router)
app.include_router(invoices_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok", "app": "InvestiCore API"}
