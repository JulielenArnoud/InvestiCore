from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.security import hash_password
from app.domain.invoice import PaymentStatus
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.access_denied_log_model import (
    AccessDeniedLogModel,
)
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.diligence_report_model import (
    DiligenceReportModel,
)
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.report_attachment_model import (
    ReportAttachmentModel,
)
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import get_db
from app.main import app


@pytest.fixture
def report_api(tmp_path, monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = Session(engine)
    monkeypatch.setattr(settings, "REPORT_ATTACHMENT_DIR", str(tmp_path / "attachments"))

    session.add_all(
        [
            UserModel(
                id=2,
                name="Carla Chefe",
                email="chefe@investicore.dev",
                hashed_password=hash_password("123456"),
                role=Role.HEAD_OF_INVESTIGATION,
            ),
            UserModel(
                id=7,
                name="Diego Investigador",
                email="investigador@investicore.dev",
                hashed_password=hash_password("123456"),
                role=Role.INVESTIGATOR,
            ),
            UserModel(
                id=8,
                name="Eva Investigadora",
                email="outra@investicore.dev",
                hashed_password=hash_password("123456"),
                role=Role.INVESTIGATOR,
            ),
        ]
    )
    session.add(
        CaseModel(
            id=9,
            title="Caso Norte",
            description="Investigação em andamento",
            status="ABERTO",
            opening_date=date(2026, 1, 1),
            priority="MEDIA",
            secrecy_level="PADRAO",
            client_id=1,
        )
    )
    session.add(
        InvoiceModel(
            id=3,
            total_value=18.5,
            issue_date=date(2026, 9, 1),
            payment_status=PaymentStatus.PENDING,
            case_id=9,
        )
    )
    session.add(
        ExpenseModel(
            id=12,
            case_id=9,
            description="Deslocamento",
            amount=18.5,
            date=date(2026, 9, 1),
            expense_type="TRANSPORTE",
            invoice_id=3,
        )
    )
    session.add(
        TaskModel(
            id=4,
            description="Diligência externa",
            status="in_progress",
            deadline=date(2026, 10, 1),
            priority="Alta",
            case_id=9,
            assigned_investigator_id=7,
        )
    )
    session.commit()

    def get_db_session_override():
        yield session

    app.dependency_overrides[get_db] = get_db_session_override
    client = TestClient(app)
    yield client, session
    app.dependency_overrides.clear()
    session.close()
    engine.dispose()


def token_for(client, email):
    response = client.post(
        "/auth/login", json={"email": email, "password": "123456"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_pending_reports_requires_head_of_investigation(report_api):
    client, _ = report_api

    assert client.get("/api/v1/reports/pending").status_code == 401
    investigator_token = token_for(client, "investigador@investicore.dev")
    response = client.get(
        "/api/v1/reports/pending", headers=auth(investigator_token)
    )
    assert response.status_code == 403


def test_investigator_submits_report_with_real_attachment_and_expense(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")

    response = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Entrevista realizada no local.", "expense_ids": "12"},
        files={"files": ("foto.jpg", b"image-bytes", "image/jpeg")},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "awaiting_approval"
    assert body["content"] == "Entrevista realizada no local."
    assert body["task_title"] == "Diligência externa"
    assert body["investigator_name"] == "Diego Investigador"
    assert body["expenses"][0]["description"] == "Deslocamento"
    assert body["attachments"][0]["filename"] == "foto.jpg"
    assert session.get(TaskModel, 4).status == "awaiting_approval"

    head_token = token_for(client, "chefe@investicore.dev")
    pending = client.get("/api/v1/reports/pending", headers=auth(head_token))
    assert [item["id"] for item in pending.json()] == [body["id"]]

    attachment = body["attachments"][0]
    download = client.get(
        f"/api/v1/reports/{body['id']}/attachments/{attachment['id']}",
        headers=auth(head_token),
    )
    assert download.status_code == 200
    assert download.content == b"image-bytes"


def test_investigator_cannot_submit_for_another_users_task(report_api):
    client, session = report_api
    token = token_for(client, "outra@investicore.dev")

    response = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(token),
        data={"content": "Não autorizado"},
    )

    assert response.status_code == 403
    assert session.query(DiligenceReportModel).count() == 0
    assert session.get(TaskModel, 4).status == "in_progress"


def test_head_must_supply_comment_and_can_return_report_for_revision(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")
    created = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Entrevista realizada."},
    )
    report_id = created.json()["id"]
    head_token = token_for(client, "chefe@investicore.dev")

    blank = client.post(
        f"/api/v1/reports/{report_id}/request-revision",
        headers=auth(head_token),
        json={"comment": "  \n "},
    )
    assert blank.status_code == 422
    assert session.get(TaskModel, 4).status == "awaiting_approval"

    returned = client.post(
        f"/api/v1/reports/{report_id}/request-revision",
        headers=auth(head_token),
        json={"comment": "Informar o horário da diligência"},
    )
    assert returned.status_code == 200
    assert returned.json()["status"] == "needs_revision"
    assert returned.json()["review_comment"] == "Informar o horário da diligência"
    assert session.get(TaskModel, 4).status == "in_progress"
    assert session.query(ReportAttachmentModel).count() == 0


def test_investigator_resubmits_report_after_revision_with_fresh_response(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")
    head_token = token_for(client, "chefe@investicore.dev")
    created = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Primeiro relato."},
    )
    report_id = created.json()["id"]
    returned = client.post(
        f"/api/v1/reports/{report_id}/request-revision",
        headers=auth(head_token),
        json={"comment": "Corrigir o relato"},
    )
    assert returned.status_code == 200

    # Defend the response even if the application's sessionmaker disables commit expiration.
    session.expire_on_commit = False
    resubmitted = client.put(
        f"/api/v1/reports/{report_id}",
        headers=auth(investigator_token),
        data={"content": "Relato corrigido e reenviado."},
    )

    assert resubmitted.status_code == 200
    assert resubmitted.json()["status"] == "awaiting_approval"
    assert resubmitted.json()["content"] == "Relato corrigido e reenviado."
    assert resubmitted.json()["review_comment"] is None
    assert session.get(TaskModel, 4).status == "awaiting_approval"
    pending = client.get("/api/v1/reports/pending", headers=auth(head_token))
    assert [item["id"] for item in pending.json()] == [report_id]


@pytest.mark.parametrize(
    ("filename", "file_content", "content_type", "expected_status"),
    [
        ("foto.gif", b"gif-bytes", "image/gif", 422),
        ("vazio.jpg", b"", "image/jpeg", 422),
        ("grande.jpg", b"x" * (25 * 1024 * 1024 + 1), "image/jpeg", 413),
    ],
    ids=["unsupported-type", "empty-file", "over-25mb"],
)
def test_invalid_report_attachments_do_not_leave_files(
    report_api, tmp_path, filename, file_content, content_type, expected_status
):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")

    response = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Relato válido."},
        files={"files": (filename, file_content, content_type)},
    )

    assert response.status_code == expected_status
    assert session.query(DiligenceReportModel).count() == 0
    assert session.get(TaskModel, 4).status == "in_progress"
    assert list((tmp_path / "attachments").glob("*.blob")) == []


def test_approval_completes_task_and_removes_report_from_pending(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")
    created = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Relatório final."},
    )
    report_id = created.json()["id"]
    head_token = token_for(client, "chefe@investicore.dev")

    approved = client.post(
        f"/api/v1/reports/{report_id}/approve", headers=auth(head_token)
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    assert session.get(TaskModel, 4).status == "completed"
    assert client.get(
        "/api/v1/reports/pending", headers=auth(head_token)
    ).json() == []

    stale = client.post(
        f"/api/v1/reports/{report_id}/approve", headers=auth(head_token)
    )
    assert stale.status_code == 409


def test_deleted_report_returns_404_when_head_tries_to_approve(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")
    created = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Relatório final."},
    )
    report_id = created.json()["id"]
    session.query(DiligenceReportModel).filter_by(id=report_id).delete()
    session.commit()
    head_token = token_for(client, "chefe@investicore.dev")

    response = client.post(
        f"/api/v1/reports/{report_id}/approve", headers=auth(head_token)
    )

    assert response.status_code == 404


def test_denied_report_and_attachment_access_is_logged(report_api):
    client, session = report_api
    investigator_token = token_for(client, "investigador@investicore.dev")
    created = client.post(
        "/api/v1/tasks/4/reports",
        headers=auth(investigator_token),
        data={"content": "Relatório final."},
        files={"files": ("foto.jpg", b"image-bytes", "image/jpeg")},
    ).json()
    report_path = f"/api/v1/reports/{created['id']}"
    attachment_path = f"{report_path}/attachments/{created['attachments'][0]['id']}"
    other_token = token_for(client, "outra@investicore.dev")

    report = client.get(report_path, headers=auth(other_token))
    attachment = client.get(attachment_path, headers=auth(other_token))

    assert report.status_code == 403
    assert attachment.status_code == 403
    logs = session.query(AccessDeniedLogModel).order_by(AccessDeniedLogModel.id).all()
    assert [(log.user_email, log.method, log.path) for log in logs] == [
        ("outra@investicore.dev", "GET", report_path),
        ("outra@investicore.dev", "GET", attachment_path),
    ]
