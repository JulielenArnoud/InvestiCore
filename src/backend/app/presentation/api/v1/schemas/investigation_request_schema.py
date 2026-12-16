"""Pydantic schemas used by the investigation requests route.

They are kept separate from the domain entity on purpose. The format that the
API receives and returns can change without affecting the domain, and vice versa.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.investigation_request import InvestigationRequest, RequestStatus


class CreateInvestigationRequestBody(BaseModel):
    """Body expected in POST /investigation-requests."""

    case_description: str = Field(
        min_length=1,
        description="Informações iniciais do caso que o cliente quer investigar.",
    )
    client_name: str | None = Field(
        default=None,
        description="Opcional. o cliente pode preferir não se identificar.",
    )
    consent_given: bool = Field(
        description="Consentimento explícito para o tratamento dos dados informados.",
    )


class DecideInvestigationRequestBody(BaseModel):
    """Corpo esperado no PATCH /investigation-requests/{id}/status."""

    decision: Literal["accepted", "rejected"]
    reason: str | None = Field(
        default=None,
        description="Opcional. Motivo da recusa.",
    )


class InvestigationRequestResponse(BaseModel):
    """Response format with the data of the registered request."""

    id: UUID
    case_description: str
    client_name: str | None
    created_at: datetime
    status: RequestStatus
    consent_given: bool
    consent_at: datetime
    decided_at: datetime | None = None
    rejection_reason: str | None = None

    @classmethod
    def from_entity(cls, request: InvestigationRequest) -> "InvestigationRequestResponse":
        return cls(
            id=request.id,
            case_description=request.case_description,
            client_name=request.client_name,
            created_at=request.created_at,
            status=request.status,
            consent_given=request.consent_given,
            consent_at=request.consent_at,
            decided_at=request.decided_at,
            rejection_reason=request.rejection_reason,
        )