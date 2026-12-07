"""Domain entity of the Investigation Request (RF09 / UC09).

It does not depend on a database, web framework or any
infrastructure detail, in accordance with RNF-MAN-01.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from app.domain.request_state import request_state_of

MAX_CASE_DESCRIPTION_LENGTH = 5000
MAX_CLIENT_NAME_LENGTH = 200
MAX_REJECTION_REASON_LENGTH = 500


class RequestStatus(str, Enum):
    """State of the request within the MVP flow."""

    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class RequestAlreadyDecidedError(ValueError):
    """Tentativa de decidir uma solicitação que já foi aceita ou recusada."""


def _utc_now() -> datetime:
    """Returns the current instant in UTC, with an explicit time zone."""

    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class InvestigationRequest:
    """An investigation request submitted by a client.

    The client may choose not to identify themselves, according to the
    alternative scenario of UC09, so client_name is optional. created_at is
    set at creation and must never be changed afterwards, in accordance with
    RNF-LEG-09. The manager's decision (accept/reject) produces a new
    instance, since the entity is immutable.
    """

    case_description: str
    client_name: str | None = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_utc_now)
    status: RequestStatus = RequestStatus.PENDING
    consent_given: bool = False
    consent_at: datetime = field(default_factory=_utc_now)
    decided_at: datetime | None = None
    rejection_reason: str | None = None

    def __post_init__(self) -> None:
        description = (self.case_description or "").strip()
        if not description:
            raise ValueError("A descrição do caso é obrigatória.")
        if not any(char.isalpha() for char in description):
            raise ValueError("A descrição do caso deve conter texto, não apenas números.")
        if len(description) > MAX_CASE_DESCRIPTION_LENGTH:
            raise ValueError(
                "A descrição do caso deve ter no máximo "
                f"{MAX_CASE_DESCRIPTION_LENGTH} caracteres."
            )

        client_name = (self.client_name or "").strip() or None
        if client_name is not None and len(client_name) > MAX_CLIENT_NAME_LENGTH:
            raise ValueError(
                "O nome do cliente deve ter no máximo "
                f"{MAX_CLIENT_NAME_LENGTH} caracteres."
            )

        if self.consent_given is not True:
            raise ValueError(
                "É necessário consentir com o tratamento dos dados para enviar a solicitação."
            )

        # A entidade é congelada (frozen), então a normalização dos
        # campos precisa usar object.__setattr__ em vez de atribuição
        # direta.
        object.__setattr__(self, "case_description", description)
        object.__setattr__(self, "client_name", client_name)

    def _ensure_can_be_decided(self) -> None:
        if not request_state_of(self.status).can_be_decided:
            raise RequestAlreadyDecidedError("Esta solicitação já foi decidida.")

    def accept(self) -> InvestigationRequest:
        """Retorna uma nova solicitação com status aceita."""

        self._ensure_can_be_decided()
        return replace(
            self,
            status=RequestStatus.ACCEPTED,
            decided_at=_utc_now(),
            rejection_reason=None,
        )

    def reject(self, reason: str | None = None) -> InvestigationRequest:
        """Retorna uma nova solicitação com status recusada e motivo opcional."""

        self._ensure_can_be_decided()
        clean_reason = (reason or "").strip() or None
        if clean_reason is not None and len(clean_reason) > MAX_REJECTION_REASON_LENGTH:
            raise ValueError(
                "O motivo da recusa deve ter no máximo "
                f"{MAX_REJECTION_REASON_LENGTH} caracteres."
            )
        return replace(
            self,
            status=RequestStatus.REJECTED,
            decided_at=_utc_now(),
            rejection_reason=clean_reason,
        )