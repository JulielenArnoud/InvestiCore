"""Implementação em memória do repositório de Investigation Request.

Serve tanto para os testes quanto para rodar o backend antes de
existir um banco de dados de verdade.
"""

from __future__ import annotations

from uuid import UUID

from app.domain.investigation_request import InvestigationRequest


class InMemoryInvestigationRequestRepository:
    """Guarda as solicitações num dicionário em memória do processo."""

    def __init__(self) -> None:
        self._requests: dict[UUID, InvestigationRequest] = {}

    def save(self, request: InvestigationRequest) -> None:
        self._requests[request.id] = request

    def find_by_id(self, request_id: UUID) -> InvestigationRequest | None:
        return self._requests.get(request_id)

    def list_all(self) -> list[InvestigationRequest]:
        return list(self._requests.values())
