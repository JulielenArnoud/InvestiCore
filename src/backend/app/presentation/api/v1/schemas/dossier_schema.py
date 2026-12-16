"""Pydantic schemas used by the dossier routes."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.dossier import Dossier


class CreateDossierBody(BaseModel):
    """Body expected in POST /dossiers."""

    investigation_request_id: UUID = Field(
        description="ID da solicitação de investigação que deu origem ao dossiê."
    )
    observations: str = Field(
        default="",
        description="Observações iniciais, opcional.",
    )


class LinkEntityBody(BaseModel):
    """Body expected in POST /dossiers/{dossier_id}/entities."""

    entity_id: int = Field(
        description="ID inteiro da entidade investigada já cadastrada."
    )


class DossierResponse(BaseModel):
    """Response format with the dossier data."""

    id: UUID
    investigation_request_id: UUID
    registration_number: str
    created_at: datetime
    observations: str
    linked_entity_ids: list[int]
    # Caso aberto junto com o dossiê (usado em tarefas, despesas e faturas).
    case_id: int | None = None

    @classmethod
    def from_entity(cls, dossier: Dossier) -> "DossierResponse":
        return cls(
            id=dossier.id,
            investigation_request_id=dossier.investigation_request_id,
            registration_number=dossier.registration_number,
            created_at=dossier.created_at,
            observations=dossier.observations,
            linked_entity_ids=list(dossier.linked_entity_ids),
            case_id=dossier.case_id,
        )