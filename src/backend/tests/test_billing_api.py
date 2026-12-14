from datetime import date, time
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import get_db
from app.main import app


@pytest.fixture
def billing_client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    session.add_all(
        [
            UserModel(id=1, name="Cliente Um", email="cliente1@test.local", hashed_password="x", role=Role.CLIENT),
            UserModel(id=2, name="Cliente Dois", email="cliente2@test.local", hashed_password="x", role=Role.CLIENT),
            UserModel(id=3, name="Back Office", email="backoffice@test.local", hashed_password="x", role=Role.BACKOFFICE_ANALYST),
            UserModel(id=4, name="Investigador", email="investigator@test.local", hashed_password="x", role=Role.INVESTIGATOR),
        ]
    )
    session.add_all(
        [
            CaseModel(id=11, title="Caso cliente um", opening_date=date(2026, 1, 1), client_id=1),
            CaseModel(id=22, title="Caso cliente dois", opening_date=date(2026, 1, 1), client_id=2),
        ]
    )
    session.commit()

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    client.db_session = session
    try:
        yield client
    finally:
        app.dependency_overrides.clear()
        session.close()
        engine.dispose()


def _auth(email: str, role: Role) -> dict[str, str]:
    token = create_access_token(email, role.value)
    return {"Authorization": f"Bearer {token}"}


def test_backoffice_registers_expense_and_receipt(billing_client, tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "EXPENSE_RECEIPT_DIR", str(tmp_path))
    response = billing_client.post(
        "/api/v1/expenses",
        headers=_auth("backoffice@test.local", Role.BACKOFFICE_ANALYST),
        data={
            "case_id": "11",
            "description": "Passagem para diligência",
            "amount": "12.35",
            "expense_date": "2026-09-05",
            "expense_type": "TRANSPORTE",
        },
        files={"receipt": ("recibo.pdf", b"%PDF-1.4 recibo", "application/pdf")},
    )
    assert response.status_code == 201, response.text
    assert response.json()["amount"] == "12.35"
    assert response.json()["receipt_filename"] == "recibo.pdf"
    receipt = billing_client.get(
        f"/api/v1/expenses/{response.json()['id']}/receipt",
        headers=_auth("backoffice@test.local", Role.BACKOFFICE_ANALYST),
    )
    assert receipt.status_code == 200
    assert receipt.content == b"%PDF-1.4 recibo"
    forbidden = billing_client.get(
        f"/api/v1/expenses/{response.json()['id']}/receipt",
        headers=_auth("cliente1@test.local", Role.CLIENT),
    )
    assert forbidden.status_code == 403
    expenses = billing_client.get(
        "/api/v1/expenses?case_id=11",
        headers=_auth("backoffice@test.local", Role.BACKOFFICE_ANALYST),
    )
    assert len(expenses.json()) == 1


def test_investigator_cannot_register_expense(billing_client):
    response = billing_client.post(
        "/api/v1/expenses",
        headers=_auth("investigator@test.local", Role.INVESTIGATOR),
        data={
            "case_id": "11",
            "description": "Lançamento indevido",
            "amount": "10.00",
            "expense_date": "2026-09-05",
            "expense_type": "OUTROS",
        },
    )
    assert response.status_code == 403


def test_preview_includes_hours_without_charging_them(billing_client):
    headers = _auth("backoffice@test.local", Role.BACKOFFICE_ANALYST)
    db = billing_client.db_session
    db.add(TaskModel(id=91, description="Diligência", deadline=date(2026, 10, 1), case_id=11))
    db.flush()
    db.add(
        FieldActivityModel(
            task_id=91,
            investigator_id=4,
            description="Entrevista presencial",
            activity_date=date(2026, 9, 1),
            start_time=time(9),
            end_time=time(12, 30),
            hours_spent=3.5,
        )
    )
    db.commit()
    for amount in ("12.35", "7.65"):
        response = billing_client.post(
            "/api/v1/expenses",
            headers=headers,
            data={
                "case_id": "11",
                "description": "Despesa real",
                "amount": amount,
                "expense_date": "2026-09-05",
                "expense_type": "OUTROS",
            },
        )
        assert response.status_code == 201, response.text
    preview = billing_client.get("/api/v1/billing/cases/11/preview", headers=headers)
    assert preview.status_code == 200, preview.text
    assert preview.json()["expense_total"] == "20.00"
    assert Decimal(preview.json()["informational_hours"]) == Decimal("3.50")


def test_invoice_issuance_returns_409_when_no_unbilled_expenses(billing_client):
    response = billing_client.post(
        "/api/v1/invoices",
        headers=_auth("backoffice@test.local", Role.BACKOFFICE_ANALYST),
        json={"case_id": 11},
    )
    assert response.status_code == 409


def test_client_lists_only_own_invoices_and_guessed_invoice_is_hidden(billing_client):
    backoffice = _auth("backoffice@test.local", Role.BACKOFFICE_ANALYST)
    client_one = _auth("cliente1@test.local", Role.CLIENT)
    for case_id in (11, 22):
        created = billing_client.post(
            "/api/v1/expenses",
            headers=backoffice,
            data={
                "case_id": str(case_id),
                "description": "Despesa faturável",
                "amount": "20.00",
                "expense_date": "2026-09-05",
                "expense_type": "OUTROS",
            },
        )
        assert created.status_code == 201, created.text
        invoice = billing_client.post(
            "/api/v1/invoices", headers=backoffice, json={"case_id": case_id}
        )
        assert invoice.status_code == 201, invoice.text
    listed = billing_client.get("/api/v1/invoices", headers=client_one)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["case_id"] == 11
    other_invoice_id = listed.json()[0]["id"] + 1
    hidden = billing_client.get(f"/api/v1/invoices/{other_invoice_id}", headers=client_one)
    assert hidden.status_code == 404


def test_anonymous_billing_request_returns_401(billing_client):
    response = billing_client.get("/api/v1/cases")
    assert response.status_code == 401


def _register_expense(client, headers, amount, expense_type):
    response = client.post(
        "/api/v1/expenses",
        headers=headers,
        data={
            "case_id": "11",
            "description": f"Despesa {expense_type}",
            "amount": amount,
            "expense_date": "2026-09-05",
            "expense_type": expense_type,
        },
    )
    assert response.status_code == 201, response.text


def test_preview_and_invoice_apply_selected_billing_strategy(billing_client):
    headers = _auth("backoffice@test.local", Role.BACKOFFICE_ANALYST)
    _register_expense(billing_client, headers, "100.00", "TRANSPORTE")
    _register_expense(billing_client, headers, "50.00", "ALIMENTACAO")

    default_preview = billing_client.get(
        "/api/v1/billing/cases/11/preview", headers=headers
    ).json()
    assert default_preview["billing_type"] == "INTEGRAL"
    assert Decimal(default_preview["billing_total"]) == Decimal("150.00")

    preview = billing_client.get(
        "/api/v1/billing/cases/11/preview",
        headers=headers,
        params={"billing_type": "POR_TIPO"},
    )
    assert preview.status_code == 200, preview.text
    assert Decimal(preview.json()["expense_total"]) == Decimal("150.00")
    assert Decimal(preview.json()["billing_total"]) == Decimal("170.00")

    issued = billing_client.post(
        "/api/v1/invoices",
        headers=headers,
        json={"case_id": 11, "billing_type": "TAXA_ADMINISTRATIVA"},
    )
    assert issued.status_code == 201, issued.text
    assert Decimal(issued.json()["total_value"]) == Decimal("165.00")


def test_invoice_rejects_unknown_billing_type(billing_client):
    headers = _auth("backoffice@test.local", Role.BACKOFFICE_ANALYST)
    _register_expense(billing_client, headers, "10.00", "OUTROS")

    response = billing_client.post(
        "/api/v1/invoices",
        headers=headers,
        json={"case_id": 11, "billing_type": "DESCONTO_SECRETO"},
    )
    assert response.status_code == 422
