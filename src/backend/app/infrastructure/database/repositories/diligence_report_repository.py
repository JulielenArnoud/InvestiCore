"""SQLAlchemy repository for diligence reports and their workflow aggregate."""

from sqlalchemy.orm import Session, joinedload

from app.application.ports.diligence_report_repository import (
    DiligenceReportDetails,
    ReportConflictError,
    ReportExpenseContext,
    ReportTaskContext,
)
from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository as DiligenceReportRepositoryPort,
)
from app.domain.diligence_report import (
    DiligenceReport,
    DiligenceReportStatus,
    ReportAttachment,
    ReportReviewEvent,
    ReviewAction,
)
from app.infrastructure.database.models.diligence_report_model import (
    DiligenceReportExpenseModel,
    DiligenceReportModel,
)
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.report_access_model import (
    ReportAccessModel,
)
from app.infrastructure.database.models.report_attachment_model import (
    ReportAttachmentModel,
)
from app.infrastructure.database.models.report_review_model import (
    ReportReviewModel,
)
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel


class DiligenceReportRepository(DiligenceReportRepositoryPort):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_task_context(self, task_id: int) -> ReportTaskContext | None:
        task = self.db.get(TaskModel, task_id)
        if task is None:
            return None
        return ReportTaskContext(
            task_id=task.id,
            case_id=task.case_id,
            investigator_id=task.assigned_investigator_id,
            status=self._normalize_task_status(task.status),
            title=task.description,
        )

    def get_expense_contexts(self, expense_ids: list[int]) -> list[ReportExpenseContext]:
        if not expense_ids:
            return []
        rows = (
            self.db.query(ExpenseModel, InvoiceModel.case_id)
            .join(InvoiceModel, InvoiceModel.id == ExpenseModel.invoice_id)
            .filter(ExpenseModel.id.in_(expense_ids))
            .all()
        )
        return [
            ReportExpenseContext(
                expense_id=expense.id,
                case_id=case_id,
                description=expense.description,
                amount=expense.amount,
                expense_date=expense.date,
                expense_type=expense.expense_type,
            )
            for expense, case_id in rows
        ]

    def create_report(
        self,
        report: DiligenceReport,
        expense_ids: list[int],
        attachments: list[ReportAttachment],
    ) -> DiligenceReport:
        task = self.db.get(TaskModel, report.task_id)
        self._validate_task_for_submission(task, report.investigator_id)
        if task.diligence_report is not None:
            raise ReportConflictError("Esta tarefa já possui um relatório.")
        self._validate_expenses(task.case_id, expense_ids)

        report_model = DiligenceReportModel(
            task_id=task.id,
            investigator_id=report.investigator_id,
            content=report.content,
            status=DiligenceReportStatus.AWAITING_APPROVAL.value,
            submitted_at=report.submitted_at,
        )
        task.status = DiligenceReportStatus.AWAITING_APPROVAL.value
        self.db.add(report_model)
        try:
            self.db.flush()
            self._add_expenses(report_model, expense_ids)
            self._add_attachments(report_model, attachments)
            self.db.commit()
            self.db.refresh(report_model)
        except Exception:
            self.db.rollback()
            raise
        return self._to_domain(report_model)

    def update_report(
        self,
        report: DiligenceReport,
        expense_ids: list[int],
        attachments: list[ReportAttachment],
    ) -> DiligenceReport:
        model = self._report_query().filter(DiligenceReportModel.id == report.report_id).first()
        task = self.db.get(TaskModel, report.task_id)
        if model is None:
            raise LookupError("Relatório não encontrado.")
        if (
            model.status != DiligenceReportStatus.NEEDS_REVISION.value
            or task is None
            or self._normalize_task_status(task.status) != "in_progress"
        ):
            raise ReportConflictError("O relatório não está mais disponível para revisão.")
        self._validate_task_for_submission(task, report.investigator_id)
        self._validate_expenses(task.case_id, expense_ids)

        changed = (
            self.db.query(DiligenceReportModel)
            .filter(
                DiligenceReportModel.id == report.report_id,
                DiligenceReportModel.status == DiligenceReportStatus.NEEDS_REVISION.value,
            )
            .update(
                {
                    DiligenceReportModel.content: report.content,
                    DiligenceReportModel.status: DiligenceReportStatus.AWAITING_APPROVAL.value,
                    DiligenceReportModel.submitted_at: report.submitted_at,
                    DiligenceReportModel.review_comment: None,
                },
                synchronize_session=False,
            )
        )
        if changed != 1:
            self.db.rollback()
            raise ReportConflictError("O relatório já foi atualizado por outra solicitação.")

        changed_task = (
            self.db.query(TaskModel)
            .filter(TaskModel.id == task.id, TaskModel.status == "in_progress")
            .update({TaskModel.status: DiligenceReportStatus.AWAITING_APPROVAL.value})
        )
        if changed_task != 1:
            self.db.rollback()
            raise ReportConflictError("A tarefa não está mais disponível para reenvio.")

        try:
            self.db.query(DiligenceReportExpenseModel).filter_by(report_id=report.report_id).delete()
            self._add_expenses(model, expense_ids)
            self._add_attachments(model, attachments)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        # Bulk updates bypass ORM state synchronization; force a reload before
        # returning in case commit expiration is disabled for this session.
        self.db.expire(model)
        return self.find_report(report.report_id)

    def find_report(self, report_id: int) -> DiligenceReport | None:
        model = self._report_query().filter(DiligenceReportModel.id == report_id).first()
        return self._to_domain(model) if model else None

    def list_pending_reports(self) -> list[DiligenceReportDetails]:
        reports = (
            self._report_query()
            .filter(DiligenceReportModel.status == DiligenceReportStatus.AWAITING_APPROVAL.value)
            .order_by(DiligenceReportModel.submitted_at.desc())
            .all()
        )
        return [self._to_details(report) for report in reports]

    def get_report_details(self, report_id: int) -> DiligenceReportDetails | None:
        model = (
            self._report_query()
            .options(joinedload(DiligenceReportModel.task).joinedload(TaskModel.case))
            .filter(DiligenceReportModel.id == report_id)
            .first()
        )
        return self._to_details(model) if model else None

    def save_review(self, report: DiligenceReport, task_status: str) -> DiligenceReport:
        if not report.review_events:
            raise ValueError("Uma decisão de revisão é obrigatória.")
        event = report.review_events[-1]
        report_id = report.report_id
        if report_id is None:
            raise LookupError("Relatório não encontrado.")

        changed = (
            self.db.query(DiligenceReportModel)
            .filter(
                DiligenceReportModel.id == report_id,
                DiligenceReportModel.status == DiligenceReportStatus.AWAITING_APPROVAL.value,
            )
            .update(
                {
                    DiligenceReportModel.status: report.status.value,
                    DiligenceReportModel.review_comment: report.review_comment,
                },
                synchronize_session=False,
            )
        )
        changed_task = (
            self.db.query(TaskModel)
            .filter(
                TaskModel.id == report.task_id,
                TaskModel.status == DiligenceReportStatus.AWAITING_APPROVAL.value,
            )
            .update({TaskModel.status: task_status}, synchronize_session=False)
        )
        if changed != 1 or changed_task != 1:
            self.db.rollback()
            raise ReportConflictError("O relatório já foi aprovado, removido ou alterado.")

        self.db.add(
            ReportReviewModel(
                report_id=report_id,
                action=event.action.value,
                reviewer_id=event.reviewer_id,
                comment=event.comment,
                created_at=event.created_at,
            )
        )
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        result = self.find_report(report_id)
        if result is None:
            raise LookupError("Relatório não encontrado após a revisão.")
        return result

    def record_attachment_download(
        self, report_id: int, attachment_id: int, user_id: int
    ) -> ReportAttachment:
        attachment = (
            self.db.query(ReportAttachmentModel)
            .filter_by(id=attachment_id, report_id=report_id)
            .first()
        )
        if attachment is None:
            raise LookupError("Anexo não encontrado.")
        self.db.add(
            ReportAccessModel(
                report_id=report_id,
                attachment_id=attachment_id,
                user_id=user_id,
            )
        )
        self.db.commit()
        return self._to_attachment_domain(attachment)

    def _report_query(self):
        return self.db.query(DiligenceReportModel).options(
            joinedload(DiligenceReportModel.attachments),
            joinedload(DiligenceReportModel.review_events),
            joinedload(DiligenceReportModel.expense_links).joinedload(
                DiligenceReportExpenseModel.expense
            ),
        )

    def _to_details(self, model: DiligenceReportModel) -> DiligenceReportDetails:
        investigator = self.db.get(UserModel, model.investigator_id)
        case = model.task.case if model.task else None
        report = self._to_domain(model)
        expenses = self.get_expense_contexts(report.expense_ids)
        return DiligenceReportDetails(
            report=report,
            task_title=model.task.description if model.task else "Tarefa não disponível",
            case_id=case.id if case else None,
            case_title=case.title if case else None,
            investigator_name=investigator.name if investigator else "Investigador",
            expenses=expenses,
        )

    def _validate_expenses(self, case_id: int | None, expense_ids: list[int]) -> None:
        if len(expense_ids) != len(set(expense_ids)):
            raise ValueError("A lista contém despesas duplicadas.")
        expenses = self.get_expense_contexts(expense_ids)
        if len(expenses) != len(expense_ids) or any(
            case_id is None or expense.case_id != case_id for expense in expenses
        ):
            raise ValueError("Existe despesa inválida ou vinculada a outro caso.")

    @staticmethod
    def _validate_task_for_submission(task: TaskModel | None, investigator_id: int) -> None:
        if task is None:
            raise LookupError("Tarefa não encontrada.")
        if task.assigned_investigator_id != investigator_id:
            raise PermissionError("A tarefa não pertence a este investigador.")
        if DiligenceReportRepository._normalize_task_status(task.status) != "in_progress":
            raise ValueError("Somente tarefas em andamento podem ser submetidas.")

    @staticmethod
    def _normalize_task_status(status: str) -> str:
        normalized = status.strip().lower().replace(" ", "_")
        aliases = {
            "em_andamento": "in_progress",
            "concluído": "completed",
            "concluido": "completed",
        }
        return aliases.get(normalized, normalized)

    @staticmethod
    def _add_expenses(report_model: DiligenceReportModel, expense_ids: list[int]) -> None:
        report_model.expense_links.extend(
            DiligenceReportExpenseModel(expense_id=expense_id)
            for expense_id in expense_ids
        )

    @staticmethod
    def _add_attachments(
        report_model: DiligenceReportModel, attachments: list[ReportAttachment]
    ) -> None:
        report_model.attachments.extend(
            ReportAttachmentModel(
                storage_key=attachment.storage_key,
                filename=attachment.filename,
                content_type=attachment.content_type,
                size_bytes=attachment.size_bytes,
                checksum=attachment.checksum,
            )
            for attachment in attachments
        )

    @staticmethod
    def _to_attachment_domain(model: ReportAttachmentModel) -> ReportAttachment:
        return ReportAttachment(
            attachment_id=model.id,
            storage_key=model.storage_key,
            filename=model.filename,
            content_type=model.content_type,
            size_bytes=model.size_bytes,
            checksum=model.checksum,
        )

    @classmethod
    def _to_domain(cls, model: DiligenceReportModel) -> DiligenceReport:
        report = DiligenceReport(
            report_id=model.id,
            task_id=model.task_id,
            investigator_id=model.investigator_id,
            content=model.content,
            status=DiligenceReportStatus(model.status),
            submitted_at=model.submitted_at,
            review_comment=model.review_comment,
            review_events=[
                ReportReviewEvent(
                    action=ReviewAction(event.action),
                    reviewer_id=event.reviewer_id,
                    comment=event.comment,
                    created_at=event.created_at,
                )
                for event in model.review_events
            ],
            expense_ids=[link.expense_id for link in model.expense_links],
            attachments=[cls._to_attachment_domain(item) for item in model.attachments],
        )
        return report
