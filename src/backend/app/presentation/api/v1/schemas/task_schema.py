"""Schemas Pydantic usados pelas rotas de tarefa."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.task import Task, TaskPriority, TaskStatus


class AssignTaskBody(BaseModel):
    """Corpo esperado no POST /tasks."""

    dossier_id: UUID = Field(description="Id do dossiê (caso) ao qual a tarefa pertence.")
    title: str = Field(min_length=1)
    description: str = Field(default="")
    due_date: date = Field(description="Data limite da tarefa.")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    investigator_id: UUID | None = Field(
        default=None,
        description="Id do investigador, opcional. Se omitido, a tarefa fica Não Atribuída.",
    )
    requested_by_role: str = Field(
        description=(
            "Perfil de quem está fazendo a requisição. Checagem provisória "
            "até a Issue 17 (autenticação/RBAC) existir. Use 'head_of_investigation'."
        ),
    )


class TaskResponse(BaseModel):
    """Formato de resposta com os dados da tarefa."""

    id: UUID
    dossier_id: UUID
    title: str
    description: str
    due_date: date
    priority: TaskPriority
    status: TaskStatus
    investigator_id: UUID | None
    created_at: datetime

    @classmethod
    def from_entity(cls, task: Task) -> "TaskResponse":
        return cls(
            id=task.id,
            dossier_id=task.dossier_id,
            title=task.title,
            description=task.description,
            due_date=task.due_date,
            priority=task.priority,
            status=task.status,
            investigator_id=task.investigator_id,
            created_at=task.created_at,
        )