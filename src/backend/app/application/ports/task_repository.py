"""Porta (interface) do repositório de Tarefa."""

from __future__ import annotations

from typing import Protocol

from app.domain.task import Task


class TaskRepository(Protocol):
    """Contrato que qualquer repositório de tarefa deve seguir."""

    def save(self, task: Task) -> Task:
        """Persiste a tarefa e retorna a entidade com seu ID atribuído."""
        ...

    def find_by_id(self, task_id: int) -> Task | None:
        """Busca uma tarefa pelo ID inteiro, ou retorna None."""
        ...

    def count_active_tasks_for_investigator(self, investigator_id: int) -> int:
        """Conta as tarefas ativas atribuídas ao investigador."""
        ...

    def list_by_investigator(self, investigator_id: int) -> list[Task]:
        """Lista as tarefas atribuídas ao investigador."""
        ...

    def list_all(self) -> list[Task]:
        """Lista todas as tarefas registradas."""
        ...