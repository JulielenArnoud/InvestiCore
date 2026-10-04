"""Caso de uso: Create Dossier (RF03 / UC03)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.dossier_repository import DossierRepository
from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.dossier import Dossier


@dataclass
class CreateDossierInput:
    """Dados necessários para abrir um dossiê a partir de uma solicitação."""

    investigation_request_id: UUID
    observations: str = ""


class CreateDossierUseCase:
    """Cria um dossiê a partir de uma solicitação de investigação existente.

    Corresponde ao cenário principal do UC03. o vínculo com
    entidades investigadas acontece depois, através do caso de uso
    Link Entity To Dossier (UC22).
    """

    def __init__(
        self,
        dossier_repository: DossierRepository,
        investigation_request_repository: InvestigationRequestRepository,
    ) -> None:
        self._dossier_repository = dossier_repository
        self._investigation_request_repository = investigation_request_repository

    def execute(self, input_data: CreateDossierInput) -> Dossier:
        # Cenário de erro do UC03: dados inválidos. aqui, uma
        # solicitação de origem que não existe.
        investigation_request = self._investigation_request_repository.find_by_id(
            input_data.investigation_request_id
        )
        if investigation_request is None:
            raise ValueError("Solicitação de investigação não encontrada.")
        if not investigation_request.consent_given:
            raise ValueError("A solicitação de investigação não possui consentimento registrado.")

        dossier = Dossier(
            investigation_request_id=investigation_request.id,
            observations=input_data.observations or "",
        )
        self._dossier_repository.save(dossier)
        return dossier

