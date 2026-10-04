"""Caso de uso: vincular Entidade Investigada a Dossiê (RF22 / UC22)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.dossier_repository import DossierRepository
from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.domain.dossier import Dossier


@dataclass
class LinkEntityToDossierInput:
    """Dados necessários para vincular uma entidade a um dossiê."""

    dossier_id: UUID
    entity_id: int


class LinkEntityToDossierUseCase:
    """Vincula uma entidade investigada já cadastrada a um dossiê."""

    def __init__(
        self,
        dossier_repository: DossierRepository,
        entity_repository: InvestigatedEntityRepository,
    ) -> None:
        self._dossier_repository = dossier_repository
        self._entity_repository = entity_repository

    def execute(self, input_data: LinkEntityToDossierInput) -> Dossier:
        dossier = self._dossier_repository.find_by_id(input_data.dossier_id)
        if dossier is None:
            raise ValueError("Dossiê não encontrado.")

        entity = self._entity_repository.find_by_id(input_data.entity_id)
        if entity is None:
            raise ValueError("Entidade investigada não encontrada.")

        dossier.link_entity(entity.id)
        self._dossier_repository.save(dossier)
        return dossier