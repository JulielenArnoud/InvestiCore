from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.application.use_cases.get_client_invoices_use_case import (
    GetClientInvoicesUseCase,
    GetInvoiceDetailUseCase,
)
from app.domain.invoice import PaymentStatus
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.repositories.billing_repository import (
    SqlAlchemyBillingRepository,
)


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

    # Setup de dados de teste:
    # Cliente 1 tem 2 casos
    # Caso 1 tem 2 faturas (1 PENDING, 1 PAID)
    # Caso 2 tem 1 fatura (PAID)
    # Cliente 2 tem 1 caso com 1 fatura
    case1 = CaseModel(
        id=1,
        title="Fraude Contábil",
        opening_date=date(2026, 1, 10),
        client_id=1,
    )
    case2 = CaseModel(
        id=2,
        title="Varredura Eletrônica",
        opening_date=date(2026, 2, 1),
        client_id=1,
    )
    case_other_client = CaseModel(
        id=3,
        title="Investigação Externa",
        opening_date=date(2026, 3, 5),
        client_id=2,
    )
    session.add_all([case1, case2, case_other_client])
    session.commit()

    inv1 = InvoiceModel(
        id=101,
        case_id=1,
        issue_date=date(2026, 2, 15),
        total_value=1500.0,
        payment_status=PaymentStatus.PENDING,
    )
    inv2 = InvoiceModel(
        id=102,
        case_id=1,
        issue_date=date(2026, 3, 1),
        total_value=3000.0,
        payment_status=PaymentStatus.PAID,
    )
    inv3 = InvoiceModel(
        id=103,
        case_id=2,
        issue_date=date(2026, 3, 10),
        total_value=850.0,
        payment_status=PaymentStatus.PAID,
    )
    inv_other = InvoiceModel(
        id=201,
        case_id=3,
        issue_date=date(2026, 3, 12),
        total_value=5000.0,
        payment_status=PaymentStatus.PENDING,
    )
    session.add_all([inv1, inv2, inv3, inv_other])
    session.commit()

    # Despesas associadas à fatura 101
    exp1 = ExpenseModel(
        id=1,
        case_id=1,
        description="Deslocamento em campo",
        amount=500.0,
        date=date(2026, 2, 12),
        expense_type="TRANSPORTE",
        invoice_id=101,
    )
    exp2 = ExpenseModel(
        id=2,
        case_id=1,
        description="Taxa de certidão",
        amount=1000.0,
        date=date(2026, 2, 14),
        expense_type="CARTORIO",
        invoice_id=101,
    )
    session.add_all([exp1, exp2])
    session.commit()

    yield session

    session.close()


def test_get_client_invoices_main_scenario(db_session):
    """
    UC14 - Main Scenario:
    Client 1 must list all of their invoices (3 invoices from their cases)
    and must not see Client 2's invoices.
    """
    repo = SqlAlchemyBillingRepository(db_session)
    use_case = GetClientInvoicesUseCase(repo)

    invoices = use_case.execute(client_id=1)

    assert len(invoices) == 3
    invoice_ids = [inv.invoice_id for inv in invoices]
    assert 101 in invoice_ids
    assert 102 in invoice_ids
    assert 103 in invoice_ids
    assert 201 not in invoice_ids


def test_get_client_invoices_with_filter(db_session):
    """
    UC14 - Alternative Scenario:
    Filter invoices by status (e.g., PAID).
    """
    repo = SqlAlchemyBillingRepository(db_session)
    use_case = GetClientInvoicesUseCase(repo)

    paid_invoices = use_case.execute(client_id=1, status_filter=PaymentStatus.PAID.value)

    assert len(paid_invoices) == 2
    for inv in paid_invoices:
        assert inv.payment_status == PaymentStatus.PAID


def test_get_invoice_detail_with_expenses(db_session):
    """
    UC14 - Step 5:
    Displays the invoice details with the associated expenses.
    """
    repo = SqlAlchemyBillingRepository(db_session)
    use_case = GetInvoiceDetailUseCase(repo)

    invoice = use_case.execute(invoice_id=101, client_id=1)

    assert invoice is not None
    assert invoice.invoice_id == 101
    assert invoice.total_amount == 1500.0
    assert len(invoice.expenses) == 2
    assert invoice.expenses[0].description == "Deslocamento em campo"


def test_get_invoice_detail_unauthorized_access(db_session):
    """
    UC14 - Error Scenario II:
    Client 1 tries to access invoice 201 (which belongs to Client 2).
    The system must block it and return None.
    """
    repo = SqlAlchemyBillingRepository(db_session)
    use_case = GetInvoiceDetailUseCase(repo)

    invoice = use_case.execute(invoice_id=201, client_id=1)

    assert invoice is None


def test_api_list_invoices_endpoints(db_session):
    """
    Tests the HTTP route GET /api/v1/invoices and /api/v1/invoices/{invoice_id}
    """
    from fastapi.testclient import TestClient

    from app.infrastructure.database.session import get_db
    from app.main import app

    # Sobrescreve a dependência do banco para usar a sessão do teste
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    from app.core.security import create_access_token
    from app.domain.roles import Role
    from app.infrastructure.database.models.user_model import UserModel

    db_session.add(UserModel(id=1, name="Cliente 1", email="client1@test.local", hashed_password="x", role=Role.CLIENT))
    db_session.commit()
    headers = {"Authorization": f"Bearer {create_access_token('client1@test.local', Role.CLIENT.value)}"}

    # 1. Listar faturas do usuário autenticado; client_id enviado pelo browser é ignorado.
    response = client.get("/api/v1/invoices/?client_id=2", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

    # 2. Filtrar faturas pelo status PAID
    response = client.get("/api/v1/invoices/?payment_status=PAID", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

    # 3. Detalhe da fatura 101 com despesas
    response = client.get("/api/v1/invoices/101?client_id=2", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 101
    assert len(data["expenses"]) == 2

    # 4. Tentativa de acessar fatura de outro cliente -> 404
    response = client.get("/api/v1/invoices/201?client_id=2", headers=headers)
    assert response.status_code == 404

    app.dependency_overrides.clear()


def test_api_generate_invoice_flow(db_session):
    """
    Testa UC04:
    - Prévia de faturamento
    - Geração de fatura com consolidação de despesas
    - Listagem de todas as faturas
    """
    from fastapi.testclient import TestClient
    from app.main import app
    from app.infrastructure.database.session import get_db
    from app.infrastructure.database.models.expense_model import ExpenseModel

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    # Cria uma despesa não faturada no caso 1
    new_exp = ExpenseModel(
        case_id=1,
        description="Material de perícia",
        amount=350.0,
        date=date(2026, 3, 20),
        expense_type="OUTROS",
    )
    db_session.add(new_exp)
    db_session.commit()

    # 1. Prévia
    resp_prev = client.get("/api/v1/invoices/preview/1")
    assert resp_prev.status_code == 200
    preview = resp_prev.json()
    assert preview["case_id"] == 1
    assert preview["total_expenses_amount"] == 350.0

    # 2. Geração da fatura
    resp_gen = client.post(
        "/api/v1/invoices/generate",
        json={"case_id": 1, "custom_amount": 500.0},
    )
    assert resp_gen.status_code == 201
    inv_data = resp_gen.json()
    assert inv_data["total_value"] == 500.0
    assert inv_data["case_id"] == 1

    # 3. Listar todas
    resp_all = client.get("/api/v1/invoices/all")
    assert resp_all.status_code == 200
    assert len(resp_all.json()) >= 4
