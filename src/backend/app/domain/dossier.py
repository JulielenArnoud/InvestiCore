"""Dossier domain entity (RF03 / UC03).

A dossier is created from an already accepted investigation
request and gathers the investigated entities related to the case.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

MAX_OBSERVATIONS_LENGTH = 5000


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Dossier:
    """An investigation dossier linked to an originating request.

    linked_entity_ids holds the integer IDs of the linked investigated
    entities. The entities live in their own repository.
    """

    investigation_request_id: UUID
    id: UUID = field(default_factory=uuid4)
    registration_number: str = field(
        default_factory=lambda: uuid4().hex[:10].upper()
    )
    created_at: datetime = field(default_factory=_utc_now)
    observations: str = ""
    linked_entity_ids: list[int] = field(default_factory=list)
    # Caso (tabela cases) aberto junto com o dossiê; é ele que liga o dossiê
    # às tarefas, despesas e faturas. None enquanto o dossiê não foi persistido.
    case_id: int | None = None

    def __post_init__(self) -> None:
        if len(self.observations) > MAX_OBSERVATIONS_LENGTH:
            raise ValueError(
                f"As observações devem ter no máximo "
                f"{MAX_OBSERVATIONS_LENGTH} caracteres."
            )

    def add_observation(self, text: str) -> None:
        """Appends an observation without erasing the previous ones."""

        text = (text or "").strip()
        if not text:
            return
        self.observations = f"{self.observations}\n{text}".strip()

    def link_entity(self, entity_id: int) -> None:
        """Links an investigated entity, avoiding duplicates."""

        if entity_id not in self.linked_entity_ids:
            self.linked_entity_ids.append(entity_id)