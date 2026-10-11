"""Domain entity for investigator-submitted diligence reports (RF02 / UC02)."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum


class DiligenceReportStatus(str, Enum):
    AWAITING_APPROVAL = "awaiting_approval"
    NEEDS_REVISION = "needs_revision"
    APPROVED = "approved"


class ReviewAction(str, Enum):
    APPROVED = "approved"
    REVISION_REQUESTED = "revision_requested"


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class ReportReviewEvent:
    action: ReviewAction
    reviewer_id: int
    comment: str | None = None
    created_at: datetime = field(default_factory=_utc_now)


@dataclass(frozen=True)
class ReportAttachment:
    storage_key: str
    filename: str
    content_type: str
    size_bytes: int
    checksum: str
    attachment_id: int | None = None


@dataclass
class DiligenceReport:
    task_id: int
    investigator_id: int
    content: str
    report_id: int | None = None
    status: DiligenceReportStatus = DiligenceReportStatus.AWAITING_APPROVAL
    submitted_at: datetime = field(default_factory=_utc_now)
    review_comment: str | None = None
    review_events: list[ReportReviewEvent] = field(default_factory=list)
    expense_ids: list[int] = field(default_factory=list)
    attachments: list[ReportAttachment] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("O texto do relatório é obrigatório.")

    def approve(self, reviewer_id: int) -> None:
        self._ensure_awaiting_approval()
        self.status = DiligenceReportStatus.APPROVED
        self.review_comment = None
        self.review_events.append(
            ReportReviewEvent(action=ReviewAction.APPROVED, reviewer_id=reviewer_id)
        )

    def request_revision(self, reviewer_id: int, comment: str) -> None:
        self._ensure_awaiting_approval()
        normalized_comment = comment.strip()
        if not normalized_comment:
            raise ValueError("O comentário da revisão é obrigatório.")

        self.status = DiligenceReportStatus.NEEDS_REVISION
        self.review_comment = normalized_comment
        self.review_events.append(
            ReportReviewEvent(
                action=ReviewAction.REVISION_REQUESTED,
                reviewer_id=reviewer_id,
                comment=normalized_comment,
            )
        )

    def resubmit(self, content: str) -> None:
        if self.status is not DiligenceReportStatus.NEEDS_REVISION:
            raise ValueError("Somente relatórios em revisão podem ser reenviados.")
        normalized_content = content.strip()
        if not normalized_content:
            raise ValueError("O texto do relatório é obrigatório.")

        self.content = normalized_content
        self.status = DiligenceReportStatus.AWAITING_APPROVAL
        self.submitted_at = _utc_now()
        self.review_comment = None

    def _ensure_awaiting_approval(self) -> None:
        if self.status is not DiligenceReportStatus.AWAITING_APPROVAL:
            raise ValueError("O relatório não está aguardando aprovação.")
