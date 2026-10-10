"""In-memory implementation of the Task repository."""

from app.domain.task import Task, TaskStatus


class InMemoryTaskRepository:
    """Stores the tasks in an in-memory dictionary of the process."""

    # Aceita tanto os status em português (fluxo legado) quanto os do enum TaskStatus.
    ACTIVE_STATUSES = {
        "Pendente",
        "Em andamento",
        TaskStatus.PENDING,
        TaskStatus.IN_PROGRESS,
    }

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_task_id = 1

    def save(self, task: Task) -> Task:
        if task.task_id is None:
            # Pula IDs já ocupados por tarefas salvas com ID explícito.
            while self._next_task_id in self._tasks:
                self._next_task_id += 1

            task.task_id = self._next_task_id
            self._next_task_id += 1

        self._tasks[task.task_id] = task
        return task

    def find_by_id(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def count_active_tasks_for_investigator(self, investigator_id: int) -> int:
        return sum(
            1
            for task in self._tasks.values()
            if task.assigned_investigator_id == investigator_id
            and task.status in self.ACTIVE_STATUSES
        )

    def list_by_investigator(self, investigator_id: int) -> list[Task]:
        return [
            task
            for task in self._tasks.values()
            if task.assigned_investigator_id == investigator_id
        ]

    def list_all(self) -> list[Task]:
        return list(self._tasks.values())