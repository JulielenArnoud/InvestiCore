"""Porta (interface) do repositório de Tarefa."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.task import Task


class TaskRepository(Protocol):
    """Contrato que qualquer repositório de tarefa deve seguir."""

    def save(self, task: Task) -> None:
        """Persiste uma tarefa nova ou atualizada."""
        ...

    def find_by_id(self, task_id: UUID) -> Task | None:
        """Busca uma tarefa pelo id, retorna None se não existir."""
        ...

    def count_active_tasks_for_investigator(self, investigator_id: UUID) -> int:
        """Conta quantas tarefas pendentes um investigador já tem.

        Usado para aplicar o limite de 3 tarefas ativas por
        investigador (Cenário de Exceção II do UC01).
        """
        ...

    def list_by_investigator(self, investigator_id: UUID) -> list[Task]:
        """Lista as tarefas atribuídas a um investigador específico."""
        ...

    def list_all(self) -> list[Task]:
        """Lista todas as tarefas registradas."""
        ...