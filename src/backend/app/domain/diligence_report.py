"""Domain entity for investigator-submitted diligence reports (RF02 / UC02).

Padrão State: o comportamento de approve / request_revision / resubmit depende
do estado atual do relatório. Cada estado é uma classe (ver "Estados" no fim
do arquivo) que sabe quais ações aceita e para qual estado o relatório vai
depois. O DiligenceReport (contexto) só delega, sem if/else sobre o status.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Protocol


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

    # --- API pública (inalterada): delega ao estado atual -------------------
    @property
    def state(self) -> "ReportState":
        """Estado atual, derivado de `status` (que continua sendo o valor persistido)."""
        return _STATES[self.status]

    def approve(self, reviewer_id: int) -> None:
        self.state.approve(self, reviewer_id)

    def request_revision(self, reviewer_id: int, comment: str) -> None:
        self.state.request_revision(self, reviewer_id, comment)

    def resubmit(self, content: str) -> None:
        self.state.resubmit(self, content)


# =============================================================================
# Estados (State pattern)
# =============================================================================
class ReportState(Protocol):
    """Interface comum: toda ação pode ser pedida, mas só alguns estados a aceitam."""

    def approve(self, report: DiligenceReport, reviewer_id: int) -> None: ...

    def request_revision(
        self, report: DiligenceReport, reviewer_id: int, comment: str
    ) -> None: ...

    def resubmit(self, report: DiligenceReport, content: str) -> None: ...


class _BaseReportState:
    """Por padrão, nenhuma ação é permitida; cada estado sobrescreve o que aceita."""

    def approve(self, report: DiligenceReport, reviewer_id: int) -> None:
        raise ValueError("O relatório não está aguardando aprovação.")

    def request_revision(
        self, report: DiligenceReport, reviewer_id: int, comment: str
    ) -> None:
        raise ValueError("O relatório não está aguardando aprovação.")

    def resubmit(self, report: DiligenceReport, content: str) -> None:
        raise ValueError("Somente relatórios em revisão podem ser reenviados.")


class AwaitingApprovalState(_BaseReportState):
    """Aguardando o chefe de investigação: pode ser aprovado ou devolvido."""

    def approve(self, report: DiligenceReport, reviewer_id: int) -> None:
        report.status = DiligenceReportStatus.APPROVED
        report.review_comment = None
        report.review_events.append(
            ReportReviewEvent(action=ReviewAction.APPROVED, reviewer_id=reviewer_id)
        )

    def request_revision(
        self, report: DiligenceReport, reviewer_id: int, comment: str
    ) -> None:
        normalized_comment = comment.strip()
        if not normalized_comment:
            raise ValueError("O comentário da revisão é obrigatório.")

        report.status = DiligenceReportStatus.NEEDS_REVISION
        report.review_comment = normalized_comment
        report.review_events.append(
            ReportReviewEvent(
                action=ReviewAction.REVISION_REQUESTED,
                reviewer_id=reviewer_id,
                comment=normalized_comment,
            )
        )


class NeedsRevisionState(_BaseReportState):
    """Devolvido ao investigador: só aceita o reenvio com o texto corrigido."""

    def resubmit(self, report: DiligenceReport, content: str) -> None:
        normalized_content = content.strip()
        if not normalized_content:
            raise ValueError("O texto do relatório é obrigatório.")

        report.content = normalized_content
        report.status = DiligenceReportStatus.AWAITING_APPROVAL
        report.submitted_at = _utc_now()
        report.review_comment = None


class ApprovedState(_BaseReportState):
    """Estado final: nenhuma ação é aceita."""


_STATES: dict[DiligenceReportStatus, ReportState] = {
    DiligenceReportStatus.AWAITING_APPROVAL: AwaitingApprovalState(),
    DiligenceReportStatus.NEEDS_REVISION: NeedsRevisionState(),
    DiligenceReportStatus.APPROVED: ApprovedState(),
}
