"""Port (interface) of the Task repository."""

from __future__ import annotations

from typing import Protocol

from app.domain.task import Task


class TaskRepository(Protocol):
    """Contract that any task repository must follow."""

    def save(self, task: Task) -> Task:
        """Persists the task and returns the entity with its assigned ID."""
        ...

    def find_by_id(self, task_id: int) -> Task | None:
        """Finds a task by its integer ID, or returns None."""
        ...

    def count_active_tasks_for_investigator(self, investigator_id: int) -> int:
        """Counts the active tasks assigned to the investigator."""
        ...

    def list_by_investigator(self, investigator_id: int) -> list[Task]:
        """Lists the tasks assigned to the investigator."""
        ...

    def list_all(self) -> list[Task]:
        """Lists all registered tasks."""
        ...