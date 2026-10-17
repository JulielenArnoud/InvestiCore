"""Domain entity of the Investigation Request (RF09 / UC09).

It does not depend on a database, web framework or any
infrastructure detail, in accordance with RNF-MAN-01.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

MAX_CASE_DESCRIPTION_LENGTH = 5000
MAX_CLIENT_NAME_LENGTH = 200


class RequestStatus(str, Enum):
    """State of the request within the MVP flow."""

    PENDING = "pending"
    UNDER_REVIEW = "under_review"


def _utc_now() -> datetime:
    """Returns the current instant in UTC, with an explicit time zone."""

    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class InvestigationRequest:
    """An investigation request submitted by a client.

    The client may choose not to identify themselves, according to the
    alternative scenario of UC09, so client_name is optional. created_at is
    set at creation and must never be changed afterwards, in accordance with
    RNF-LEG-09.
    """

    case_description: str
    client_name: str | None = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_utc_now)
    status: RequestStatus = RequestStatus.PENDING
    consent_given: bool = False
    consent_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        description = (self.case_description or "").strip()
        if not description:
            raise ValueError("A descrição do caso é obrigatória.")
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