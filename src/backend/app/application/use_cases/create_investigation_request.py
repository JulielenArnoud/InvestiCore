"""Use case: Create Investigation Request (RF09 / UC09)."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.investigation_request import InvestigationRequest


@dataclass
class CreateInvestigationRequestInput:
    """Data coming from the client to open a request."""

    case_description: str
    client_name: str | None = None
    consent_given: bool = False


class CreateInvestigationRequestUseCase:
    """Registers a new investigation request.

    Corresponds to the main scenario of UC09. The system validates the
    data and registers the request, making it available for the
    Back-Office Analyst to review later.
    """

    def __init__(self, repository: InvestigationRequestRepository) -> None:
        self._repository = repository

    def execute(self, input_data: CreateInvestigationRequestInput) -> InvestigationRequest:
        # A validação de campo obrigatório mora na própria entidade,
        # então um dado inválido já levanta ValueError antes de
        # chegar ao repositório.
        request = InvestigationRequest(
            case_description=input_data.case_description,
            client_name=input_data.client_name,
            consent_given=input_data.consent_given,
        )
        self._repository.save(request)
        return request
