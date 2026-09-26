"""Porta (interface) do repositório de Investigation Request.

O caso de uso depende só disso, nunca de uma implementação concreta
de banco de dados.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.investigation_request import InvestigationRequest


class InvestigationRequestRepository(Protocol):
    """Contrato que qualquer repositório de solicitação deve seguir."""

    def save(self, request: InvestigationRequest) -> None:
        """Persiste uma nova solicitação."""
        ...

    def find_by_id(self, request_id: UUID) -> InvestigationRequest | None:
        """Busca uma solicitação pelo id, retorna None se não existir."""
        ...

    def list_all(self) -> list[InvestigationRequest]:
        """Lista todas as solicitações registradas."""
        ...
