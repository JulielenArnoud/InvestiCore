"""Schemas Pydantic usados pela rota de investigation requests.

Ficam separados da entidade de domínio de propósito. o formato que a
API recebe e devolve pode mudar sem afetar o domínio, e vice-versa.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.investigation_request import InvestigationRequest, RequestStatus


class CreateInvestigationRequestBody(BaseModel):
    """Corpo esperado no POST /investigation-requests."""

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


class InvestigationRequestResponse(BaseModel):
    """Formato de resposta com os dados da solicitação registrada."""

    id: UUID
    case_description: str
    client_name: str | None
    created_at: datetime
    status: RequestStatus
    consent_given: bool
    consent_at: datetime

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
        )
