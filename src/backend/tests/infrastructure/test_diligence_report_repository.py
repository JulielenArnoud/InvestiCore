from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.application.ports.diligence_report_repository import ReportConflictError
from app.domain.diligence_report import DiligenceReport, ReportAttachment
from app.domain.roles import Role
from app.domain.invoice import PaymentStatus
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.diligence_report_model import DiligenceReportModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.report_access_model import ReportAccessModel
from app.infrastructure.database.models.report_attachment_model import ReportAttachmentModel
from app.infrastructure.database.models.report_review_model import ReportReviewModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.repositories.diligence_report_repository import (
    DiligenceReportRepository,
)


@pytest.fixture
def report_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        case = CaseModel(
            id=9,
            title="Caso Norte",
            description="",
            status="ABERTO",
            opening_date=date(2026, 1, 1),
            priority="MEDIA",
            secrecy_level="PADRAO",
            client_id=1,
        )
        session.add(case)
        session.flush()
        invoice = InvoiceModel(
            id=3,
            total_value=18.5,
            issue_date=date(2026, 9, 1),
            payment_status=PaymentStatus.PENDING,
            case_id=9,
        )
        session.add(invoice)
        session.add(
            ExpenseModel(
                id=12,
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
        yield session
    engine.dispose()


def test_create_report_updates_task_and_persists_expense_and_attachment(report_db):
    repository = DiligenceReportRepository(report_db)
    report = DiligenceReport(task_id=4, investigator_id=7, content="Relato")
    attachment = ReportAttachment(
        storage_key="generated-key",
        filename="foto.jpg",
        content_type="image/jpeg",
        size_bytes=4,
        checksum="sha256:abc",
    )

    saved = repository.create_report(report, [12], [attachment])

    assert saved.report_id is not None
    assert saved.expense_ids == [12]
    assert saved.attachments[0].filename == "foto.jpg"
    assert report_db.get(TaskModel, 4).status == "awaiting_approval"
    assert report_db.query(DiligenceReportModel).count() == 1
    assert report_db.query(ReportAttachmentModel).count() == 1


def test_repository_rejects_expense_from_a_different_case(report_db):
    repository = DiligenceReportRepository(report_db)
    report = DiligenceReport(task_id=4, investigator_id=7, content="Relato")

    with pytest.raises(ValueError, match="despesa"):
        repository.create_report(report, [999], [])

    assert report_db.query(DiligenceReportModel).count() == 0
    assert report_db.get(TaskModel, 4).status == "in_progress"


def test_review_updates_report_task_and_appends_review_event(report_db):
    repository = DiligenceReportRepository(report_db)
    report = repository.create_report(
        DiligenceReport(task_id=4, investigator_id=7, content="Relato"), [], []
    )
    report.request_revision(reviewer_id=2, comment="Informar o horário")

    repository.save_review(report, task_status="in_progress")

    persisted = repository.find_report(report.report_id)
    assert persisted.review_comment == "Informar o horário"
    assert len(persisted.review_events) == 1
    assert report_db.get(TaskModel, 4).status == "in_progress"
    assert report_db.query(ReportReviewModel).count() == 1


def test_stale_review_conflict_does_not_change_completed_task(report_db):
    repository = DiligenceReportRepository(report_db)
    report = repository.create_report(
        DiligenceReport(task_id=4, investigator_id=7, content="Relato"), [], []
    )
    stale_snapshot = repository.find_report(report.report_id)
    report.approve(reviewer_id=2)
    repository.save_review(report, task_status="completed")

    stale_snapshot.request_revision(reviewer_id=3, comment="Reabrir")
    with pytest.raises(ReportConflictError):
        repository.save_review(stale_snapshot, task_status="in_progress")

    assert repository.find_report(report.report_id).status.value == "approved"
    assert report_db.get(TaskModel, 4).status == "completed"


def test_attachment_download_is_audited(report_db):
    repository = DiligenceReportRepository(report_db)
    report = repository.create_report(
        DiligenceReport(task_id=4, investigator_id=7, content="Relato"),
        [],
        [
            ReportAttachment(
                storage_key="generated-key",
                filename="audio.ogg",
                content_type="audio/ogg",
                size_bytes=4,
                checksum="sha256:abc",
            )
        ],
    )
    attachment_id = report.attachments[0].attachment_id

    repository.record_attachment_download(report.report_id, attachment_id, user_id=2)

    audit = report_db.query(ReportAccessModel).one()
    assert audit.report_id == report.report_id
    assert audit.attachment_id == attachment_id
    assert audit.user_id == 2
    assert audit.downloaded_at is not None
