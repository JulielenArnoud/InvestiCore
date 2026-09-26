"""Entidade de domínio Log de Auditoria (RF12 / UC12).

Cada consulta a uma evidência gera um registro imutável aqui. Não
existe, em lugar nenhum do código, um jeito de editar ou apagar uma
entrada já criada, conforme RNF-LEG-07 e RNF-LEG-09.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class AuditLogEntry:
    """Um registro de que alguém consultou uma evidência.

    Congelado (frozen) e sem nenhum método de alteração: uma vez
    criado, o registro não pode ser modificado em memória.
    """

    evidence_id: UUID
    accessed_by: str
    action: str
    id: UUID = field(default_factory=uuid4)
    accessed_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        accessed_by = (self.accessed_by or "").strip()
        if not accessed_by:
            raise ValueError("É obrigatório registrar quem acessou a evidência.")
        object.__setattr__(self, "accessed_by", accessed_by)