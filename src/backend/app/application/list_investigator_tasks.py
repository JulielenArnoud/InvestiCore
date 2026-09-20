from typing import Protocol

from app.domain.task import Task


class TaskRepository(Protocol):
    def list_all(self) -> list[Task]: ...


class ListInvestigatorTasks:
    def __init__(self, task_repository: TaskRepository):
        self._task_repository = task_repository

    def execute(self, authenticated_investigator_id: int) -> list[Task]:
        return [
            task
            for task in self._task_repository.list_all()
            if task.assigned_investigator_id == authenticated_investigator_id
        ]
