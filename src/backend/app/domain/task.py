"""Entidade de domínio Tarefa (RF01 / UC01).

Uma tarefa é criada pelo Chefe de Investigação, vinculada a um caso
(aqui representado pelo Dossiê) e, opcionalmente, atribuída a um
Investigador.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

MAX_TITLE_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 2000
MAX_ACTIVE_TASKS_PER_INVESTIGATOR = 3


class TaskStatus(str, Enum):
    """Status da tarefa, conforme as pós-condições do UC01."""

    PENDING = "pending"
    UNASSIGNED = "unassigned"


class TaskPriority(str, Enum):
    """Prioridade da tarefa."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Task:
    """Uma tarefa ou diligência vinculada a um caso (dossiê).

    investigator_id é None quando a tarefa é salva sem atribuição
    (Cenário Alternativo do UC01), e status reflete isso
    automaticamente em __post_init__.
    """

    dossie_id: UUID
    title: str
    description: str
    due_date: date
    priority: TaskPriority = TaskPriority.MEDIUM
    investigator_id: UUID | None = None
    id: UUID = field(default_factory=uuid4)
    status: TaskStatus = field(init=False, default=TaskStatus.UNASSIGNED)
    created_at: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        title = (self.title or "").strip()
        if not title:
            raise ValueError("O título da tarefa é obrigatório.")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValueError(f"O título deve ter no máximo {MAX_TITLE_LENGTH} caracteres.")

        description = (self.description or "").strip()
        if len(description) > MAX_DESCRIPTION_LENGTH:
            raise ValueError(
                f"A descrição deve ter no máximo {MAX_DESCRIPTION_LENGTH} caracteres."
            )

        # Cenário de Exceção I do UC01: data limite inválida.
        if self.due_date < date.today():
            raise ValueError("A data limite não pode ser anterior à data atual.")

        self.title = title
        self.description = description
        self.status = TaskStatus.PENDING if self.investigator_id is not None else TaskStatus.UNASSIGNED