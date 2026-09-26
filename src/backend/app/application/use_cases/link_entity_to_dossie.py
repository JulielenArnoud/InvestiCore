"""Caso de uso: Link Entity To Dossie (RF22 / UC22)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.dossie_repository import DossieRepository
from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.domain.dossie import Dossie


@dataclass
class LinkEntityToDossieInput:
    """Dados necessários para vincular uma entidade a um dossiê."""

    dossie_id: UUID
    entity_id: UUID


class LinkEntityToDossieUseCase:
    """Vincula uma entidade investigada, já cadastrada, a um dossiê.

    Corresponde ao Cenário Alternativo I do UC22 (Vincular Entidade
    Existente), e também é o passo final do cenário principal, depois
    que a entidade acabou de ser cadastrada.
    """

    def __init__(
        self,
        dossie_repository: DossieRepository,
        entity_repository: InvestigatedEntityRepository,
    ) -> None:
        self._dossie_repository = dossie_repository
        self._entity_repository = entity_repository

    def execute(self, input_data: LinkEntityToDossieInput) -> Dossie:
        dossie = self._dossie_repository.find_by_id(input_data.dossie_id)
        if dossie is None:
            raise ValueError("Dossiê não encontrado.")

        entity = self._entity_repository.find_by_id(input_data.entity_id)
        if entity is None:
            raise ValueError("Entidade investigada não encontrada.")

        dossie.link_entity(entity.id)
        self._dossie_repository.save(dossie)
        return dossie

