"""Schemas Pydantic usados pelas rotas de dossiê."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.dossie import Dossie


class CreateDossieBody(BaseModel):
    """Corpo esperado no POST /dossies."""

    investigation_request_id: UUID = Field(
        description="ID da solicitação de investigação que deu origem ao dossiê."
    )
    observations: str = Field(
        default="",
        description="Observações iniciais, opcional.",
    )


class LinkEntityBody(BaseModel):
    """Corpo esperado no POST /dossies/{dossie_id}/entities."""

    entity_id: int = Field(
        description="ID inteiro da entidade investigada já cadastrada."
    )


class DossieResponse(BaseModel):
    """Formato de resposta com os dados do dossiê."""

    id: UUID
    investigation_request_id: UUID
    registration_number: str
    created_at: datetime
    observations: str
    linked_entity_ids: list[int]

    @classmethod
    def from_entity(cls, dossie: Dossie) -> "DossieResponse":
        return cls(
            id=dossie.id,
            investigation_request_id=dossie.investigation_request_id,
            registration_number=dossie.registration_number,
            created_at=dossie.created_at,
            observations=dossie.observations,
            linked_entity_ids=list(dossie.linked_entity_ids),
        )