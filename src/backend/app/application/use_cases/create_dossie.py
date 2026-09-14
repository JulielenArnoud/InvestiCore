"""Caso de uso: Create Dossie (RF03 / UC03)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.dossie_repository import DossieRepository
from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.dossie import Dossie


@dataclass
class CreateDossieInput:
    """Dados necessários para abrir um dossiê a partir de uma solicitação."""

    investigation_request_id: UUID
    observations: str = ""


class CreateDossieUseCase:
    """Cria um dossiê a partir de uma solicitação de investigação existente.

    Corresponde ao cenário principal do UC03. o vínculo com
    entidades investigadas acontece depois, através do caso de uso
    Link Entity To Dossie (UC22).
    """

    def __init__(
        self,
        dossie_repository: DossieRepository,
        investigation_request_repository: InvestigationRequestRepository,
    ) -> None:
        self._dossie_repository = dossie_repository
        self._investigation_request_repository = investigation_request_repository

    def execute(self, input_data: CreateDossieInput) -> Dossie:
        # Cenário de erro do UC03: dados inválidos. aqui, uma
        # solicitação de origem que não existe.
        investigation_request = self._investigation_request_repository.find_by_id(
            input_data.investigation_request_id
        )
        if investigation_request is None:
            raise ValueError("Solicitação de investigação não encontrada.")

        dossie = Dossie(
            investigation_request_id=investigation_request.id,
            observations=input_data.observations or "",
        )
        self._dossie_repository.save(dossie)
        return dossie

