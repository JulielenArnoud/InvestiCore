"""Caso de uso: Create Or Update Investigated Entity (RF22 / UC22)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.domain.investigated_entity import InvestigatedEntity, InvestigatedEntityType


class DuplicateInvestigatedEntityError(Exception):
    """Levantada quando já existe uma entidade com o mesmo documento.

    Corresponde ao Cenário de Erro I do UC22 (Possível Duplicidade).
    Fica separada de ValueError porque o tratamento na API é
    diferente: aqui o analista precisa escolher entre vincular a
    entidade existente ou corrigir os dados, não é um erro de
    validação comum.
    """

    def __init__(self, existing_entity: InvestigatedEntity) -> None:
        self.existing_entity = existing_entity
        super().__init__(
            f"Já existe uma entidade cadastrada com o documento '{existing_entity.document}'."
        )


@dataclass
class CreateInvestigatedEntityInput:
    """Dados para cadastrar uma nova entidade investigada."""

    name: str
    entity_type: InvestigatedEntityType
    document: str | None = None
    address: str | None = None


@dataclass
class UpdateInvestigatedEntityInput:
    """Dados para editar uma entidade investigada já existente."""

    entity_id: UUID
    name: str
    document: str | None = None
    address: str | None = None


class CreateOrUpdateInvestigatedEntityUseCase:
    """Cadastra uma nova entidade investigada ou edita uma já existente."""

    def __init__(self, repository: InvestigatedEntityRepository) -> None:
        self._repository = repository

    def create(self, input_data: CreateInvestigatedEntityInput) -> InvestigatedEntity:
        document = (input_data.document or "").strip() or None

        if document is not None:
            existing = self._repository.find_by_document(document)
            if existing is not None:
                raise DuplicateInvestigatedEntityError(existing)

        entity = InvestigatedEntity(
            name=input_data.name,
            entity_type=input_data.entity_type,
            document=document,
            address=input_data.address,
        )
        self._repository.save(entity)
        return entity

    def update(self, input_data: UpdateInvestigatedEntityInput) -> InvestigatedEntity:
        entity = self._repository.find_by_id(input_data.entity_id)
        if entity is None:
            raise ValueError("Entidade investigada não encontrada.")

        document = (input_data.document or "").strip() or None
        if document is not None:
            existing = self._repository.find_by_document(document)
            if existing is not None and existing.id != entity.id:
                raise DuplicateInvestigatedEntityError(existing)

        entity.update_details(name=input_data.name, document=document, address=input_data.address)
        self._repository.save(entity)
        return entity

