from datetime import date
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.infrastructure.database.base import Base
from app.infrastructure.database.session import get_db
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.repositories.expense_repository import ExpenseRepository
from app.application.dtos.expense_dto import CreateExpenseDTO
from app.application.use_cases.expense_use_cases import (
    RegisterExpenseUseCase,
    ListCaseExpensesUseCase,
    ListCasesUseCase,
)
from app.domain.expense import Expense
from app.main import app


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    # Caso de teste 1
    case1 = CaseModel(
        id=1,
        title="Investigação de Fraude Financeira",
        opening_date=date(2026, 1, 15),
        client_id=1,
        status="ABERTO",
    )
    case2 = CaseModel(
        id=2,
        title="Espionagem Industrial",
        opening_date=date(2026, 2, 20),
        client_id=1,
        status="EM_ANDAMENTO",
    )
    session.add_all([case1, case2])
    session.commit()

    yield session
    session.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ==========================================
# TESTES DE DOMÍNIO
# ==========================================

def test_expense_domain_valid():
    exp = Expense(
        expense_id=None,
        description="Combustível para diligência",
        amount=150.0,
        date=date(2026, 9, 28),
        expense_type="TRANSPORTE",
        case_id=1,
    )
    assert exp.amount == 150.0
    assert exp.expense_type == "TRANSPORTE"
    assert exp.is_consolidated is False

    exp.consolidar()
    assert exp.is_consolidated is True


def test_expense_domain_invalid_amount():
    with pytest.raises(ValueError, match="maior que zero"):
        Expense(
            expense_id=None,
            description="Despesa inválida",
            amount=0,
            date=date(2026, 9, 28),
        )


def test_expense_domain_empty_description():
    with pytest.raises(ValueError, match="descrição da despesa é obrigatória"):
        Expense(
            expense_id=None,
            description="  ",
            amount=50.0,
            date=date(2026, 9, 28),
        )


# ==========================================
# TESTES DE CASO DE USO (UC07)
# ==========================================

def test_register_expense_use_case_success(db_session):
    repo = ExpenseRepository(db_session)
    use_case = RegisterExpenseUseCase(repo)

    dto = CreateExpenseDTO(
        case_id=1,
        description="Taxa de cartório para certidão de imóvel",
        amount=120.50,
        expense_date=date(2026, 9, 28),
        expense_type="CARTORIO",
        receipt_url="https://storage.exemplo.com/recibo123.pdf",
    )
    saved = use_case.execute(dto)

    assert saved.id is not None
    assert saved.case_id == 1
    assert saved.amount == 120.50
    assert saved.description == "Taxa de cartório para certidão de imóvel"
    assert saved.expense_type == "CARTORIO"
    assert saved.receipt_url == "https://storage.exemplo.com/recibo123.pdf"


def test_register_expense_use_case_case_not_found(db_session):
    repo = ExpenseRepository(db_session)
    use_case = RegisterExpenseUseCase(repo)

    dto = CreateExpenseDTO(
        case_id=999,  # Caso inexistente
        description="Despesa órfã",
        amount=50.0,
        expense_date=date(2026, 9, 28),
    )
    with pytest.raises(ValueError, match="não encontrado"):
        use_case.execute(dto)


def test_list_case_expenses_use_case(db_session):
    repo = ExpenseRepository(db_session)
    reg_use_case = RegisterExpenseUseCase(repo)
    list_use_case = ListCaseExpensesUseCase(repo)

    dto1 = CreateExpenseDTO(
        case_id=1,
        description="Hotel em Porto Alegre",
        amount=300.0,
        expense_date=date(2026, 9, 20),
        expense_type="HOSPEDAGEM",
    )
    dto2 = CreateExpenseDTO(
        case_id=1,
        description="Alimentação em campo",
        amount=85.0,
        expense_date=date(2026, 9, 21),
        expense_type="ALIMENTACAO",
    )
    reg_use_case.execute(dto1)
    reg_use_case.execute(dto2)

    expenses = list_use_case.execute(case_id=1)
    assert len(expenses) == 2
    # Caso 2 não tem despesas
    assert len(list_use_case.execute(case_id=2)) == 0


# ==========================================
# TESTES DE API (FastAPI)
# ==========================================

def test_api_list_cases_and_register_expense(client):
    # 1. Listar casos
    resp_cases = client.get("/api/v1/expenses/cases")
    assert resp_cases.status_code == 200
    cases_data = resp_cases.json()
    assert len(cases_data) >= 2
    assert cases_data[0]["id"] == 1

    # 2. Registrar despesa
    payload = {
        "case_id": 1,
        "description": "Pedágio viagem de investigação",
        "amount": 42.0,
        "expense_date": "2026-09-28",
        "expense_type": "TRANSPORTE",
        "receipt_url": "comprovante_pedagio.png",
    }
    resp_create = client.post("/api/v1/expenses/", json=payload)
    assert resp_create.status_code == 201
    created_data = resp_create.json()
    assert created_data["id"] is not None
    assert created_data["case_id"] == 1
    assert created_data["amount"] == 42.0

    # 3. Listar despesas do caso
    resp_list = client.get("/api/v1/expenses/case/1")
    assert resp_list.status_code == 200
    list_data = resp_list.json()
    assert len(list_data) == 1
    assert list_data[0]["description"] == "Pedágio viagem de investigação"


def test_api_register_expense_validation_error(client):
    # Valor negativo ou zero
    payload = {
        "case_id": 1,
        "description": "Valor zerado",
        "amount": 0,
        "expense_date": "2026-09-28",
    }
    resp = client.post("/api/v1/expenses/", json=payload)
    assert resp.status_code == 422  # Pydantic validation error


def test_api_register_expense_case_not_found(client):
    payload = {
        "case_id": 8888,
        "description": "Despesa caso fantasma",
        "amount": 100.0,
        "expense_date": "2026-09-28",
    }
    resp = client.post("/api/v1/expenses/", json=payload)
    assert resp.status_code == 404
