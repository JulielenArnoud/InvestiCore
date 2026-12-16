"""HTTP response contracts for diligence report review."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.application.ports.diligence_report_repository import DiligenceReportDetails


class ReportAttachmentResponse(BaseModel):
    id: int
    filename: str
    content_type: str
    size_bytes: int
    checksum: str
    download_url: str


class ReportExpenseResponse(BaseModel):
    id: int
    description: str
    amount: float
    date: datetime | str
    expense_type: str


class ReportReviewEventResponse(BaseModel):
    action: str
    reviewer_id: int
    comment: str | None
    created_at: datetime


class DiligenceReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    task_title: str
    case_id: int | None
    case_title: str | None
    investigator_id: int
    investigator_name: str
    content: str
    status: str
    submitted_at: datetime
    review_comment: str | None
    attachments: list[ReportAttachmentResponse]
    expenses: list[ReportExpenseResponse]
    review_events: list[ReportReviewEventResponse]

    @classmethod
    def from_details(cls, details: DiligenceReportDetails) -> "DiligenceReportResponse":
        report = details.report
        return cls(
            id=report.report_id,
            task_id=report.task_id,
            task_title=details.task_title,
            case_id=details.case_id,
            case_title=details.case_title,
            investigator_id=report.investigator_id,
            investigator_name=details.investigator_name,
            content=report.content,
            status=report.status.value,
            submitted_at=report.submitted_at,
            review_comment=report.review_comment,
            attachments=[
                ReportAttachmentResponse(
                    id=attachment.attachment_id,
                    filename=attachment.filename,
                    content_type=attachment.content_type,
                    size_bytes=attachment.size_bytes,
                    checksum=attachment.checksum,
                    download_url=(
                        f"/api/v1/reports/{report.report_id}/attachments/"
                        f"{attachment.attachment_id}"
                    ),
                )
                for attachment in report.attachments
            ],
            expenses=[
                ReportExpenseResponse(
                    id=expense.expense_id,
                    description=expense.description,
                    amount=expense.amount,
                    date=expense.expense_date,
                    expense_type=expense.expense_type,
                )
                for expense in details.expenses
            ],
            review_events=[
                ReportReviewEventResponse(
                    action=event.action.value,
                    reviewer_id=event.reviewer_id,
                    comment=event.comment,
                    created_at=event.created_at,
                )
                for event in report.review_events
            ],
        )
