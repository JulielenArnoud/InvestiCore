"""Caso de uso: Create Investigation Request (RF09 / UC09)."""

from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.investigation_request import InvestigationRequest


@dataclass
class CreateInvestigationRequestInput:
    """Dados que chegam do cliente para abrir uma solicitação."""

    case_description: str
    client_name: str | None = None
    consent_given: bool = False


class CreateInvestigationRequestUseCase:
    """Registra uma nova solicitação de investigação.

    Corresponde ao cenário principal do UC09. o sistema valida os
    dados e registra a solicitação, deixando-a disponível para o
    Back-Office Analyst analisar depois.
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
