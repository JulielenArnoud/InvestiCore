"""Pydantic schemas used by the task routes."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.task import Task, TaskPriority
from app.domain.task_labels import priority_label, status_label


class AssignTaskBody(BaseModel):
    """Body expected in POST /task-assignments."""

    dossier_id: UUID = Field(description="Id do dossiê (caso) ao qual a tarefa pertence.")
    title: str = Field(min_length=1)
    description: str = Field(default="")
    due_date: date = Field(description="Data limite da tarefa.")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    investigator_id: int | None = Field(
        default=None,
        description="Id (inteiro) do investigador, opcional.",
    )
    requested_by_role: str | None = Field(
        default=None,
        description="Ignorado: o perfil vem do token de autenticação.",
    )


class TaskResponse(BaseModel):
    """Response format with the task data."""

    id: int
    dossier_id: UUID | None = None
    title: str
    description: str
    due_date: date
    priority: str
    status: str
    investigator_id: int | None = None
    created_at: datetime

    @classmethod
    def from_entity(cls, task: Task) -> "TaskResponse":
        return cls(
            id=task.id,
            dossier_id=task.dossier_id,
            title=task.title,
            description=task.description,
            due_date=task.due_date,
            priority=priority_label(task.priority),
            status=status_label(task.status),
            investigator_id=task.investigator_id,
            created_at=task.created_at,
        )