"""Caso de uso: gestor aceita ou recusa uma solicitação (RF09 / UC09)."""

from __future__ import annotations

from uuid import UUID

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.investigation_request import InvestigationRequest


class InvestigationRequestNotFoundError(LookupError):
    """Solicitação não encontrada."""


class DecideInvestigationRequestUseCase:
    def __init__(self, repository: InvestigationRequestRepository) -> None:
        self._repository = repository

    def accept(self, request_id: UUID) -> InvestigationRequest:
        request = self._get(request_id)
        decided = request.accept()
        self._repository.save(decided)
        return decided

    def reject(self, request_id: UUID, reason: str | None = None) -> InvestigationRequest:
        request = self._get(request_id)
        decided = request.reject(reason)
        self._repository.save(decided)
        return decided

    def _get(self, request_id: UUID) -> InvestigationRequest:
        request = self._repository.find_by_id(request_id)
        if request is None:
            raise InvestigationRequestNotFoundError("Solicitação não encontrada.")
        return request