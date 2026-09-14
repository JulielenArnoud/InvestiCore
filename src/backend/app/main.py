from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.infrastructure.database.base import Base
from app.infrastructure.database.session import engine
# Importar models para registro de tabelas no metadata do SQLAlchemy
from app.infrastructure.database.models.case_model import CaseModel  # noqa: F401
from app.infrastructure.database.models.invoice_model import InvoiceModel  # noqa: F401
from app.infrastructure.database.models.expense_model import ExpenseModel  # noqa: F401

from app.presentation.api.v1.invoices import router as invoices_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Criação das tabelas do banco de dados na inicialização
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="InvestiCore API",
    description="Backend para o sistema InvestiCore - Gestão de Investigações Corporativas",
    version="0.1.0",
    lifespan=lifespan,
)

# Registro das rotas da v1
app.include_router(invoices_router, prefix="/api/v1")


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "ok", "app": "InvestiCore API"}
