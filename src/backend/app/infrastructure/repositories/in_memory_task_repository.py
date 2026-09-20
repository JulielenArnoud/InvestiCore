"""Implementação em memória do repositório de Tarefa."""

from __future__ import annotations

from uuid import UUID

from app.domain.task import Task, TaskStatus


class InMemoryTaskRepository:
    """Guarda as tarefas num dicionário em memória do processo."""

    def __init__(self) -> None:
        self._tasks: dict[UUID, Task] = {}

    def save(self, task: Task) -> None:
        self._tasks[task.id] = task

    def find_by_id(self, task_id: UUID) -> Task | None:
        return self._tasks.get(task_id)

    def count_active_tasks_for_investigator(self, investigator_id: UUID) -> int:
        return sum(
            1
            for task in self._tasks.values()
            if task.investigator_id == investigator_id and task.status == TaskStatus.PENDING
        )

    def list_by_investigator(self, investigator_id: UUID) -> list[Task]:
        return [task for task in self._tasks.values() if task.investigator_id == investigator_id]

    def list_all(self) -> list[Task]:
        return list(self._tasks.values())