"""Entidade de domínio Dossiê (RF03 / UC03).

Um dossiê é criado a partir de uma solicitação de investigação já
aceita e reúne as entidades investigadas relacionadas ao caso.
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
    """Um dossiê de investigação vinculado a uma solicitação de origem.

    linked_entity_ids guarda os IDs inteiros das entidades investigadas
    vinculadas. As entidades ficam em seu próprio repositório.
    """

    investigation_request_id: UUID
    id: UUID = field(default_factory=uuid4)
    registration_number: str = field(
        default_factory=lambda: uuid4().hex[:10].upper()
    )
    created_at: datetime = field(default_factory=_utc_now)
    observations: str = ""
    linked_entity_ids: list[int] = field(default_factory=list)

    def __post_init__(self) -> None:
        if len(self.observations) > MAX_OBSERVATIONS_LENGTH:
            raise ValueError(
                f"As observações devem ter no máximo "
                f"{MAX_OBSERVATIONS_LENGTH} caracteres."
            )

    def add_observation(self, text: str) -> None:
        """Acrescenta uma observação sem apagar as anteriores."""

        text = (text or "").strip()
        if not text:
            return
        self.observations = f"{self.observations}\n{text}".strip()

    def link_entity(self, entity_id: int) -> None:
        """Vincula uma entidade investigada, evitando duplicidade."""

        if entity_id not in self.linked_entity_ids:
            self.linked_entity_ids.append(entity_id)