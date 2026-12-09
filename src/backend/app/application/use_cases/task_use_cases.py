"""Task use cases (UC01 and UC20)."""

from datetime import date

from app.application.dtos.task_dto import CreateTaskDTO
from app.application.ports.task_repository import TaskRepository
from app.domain.task import Task


class CreateTaskUseCase:
    """Creates a task, validates domain rules and requests its persistence."""

    def __init__(self, task_repository: TaskRepository) -> None:
        self.task_repository = task_repository

    def execute(self, dto: CreateTaskDTO) -> Task:
        initial_status = (
            "Pendente"
            if dto.assigned_investigator_id is not None
            else "Não Atribuída"
        )

        active_count = 0
        if dto.assigned_investigator_id is not None:
            active_count = (
                self.task_repository.count_active_tasks_for_investigator(
                    dto.assigned_investigator_id
                )
            )

        task = Task(
            task_id=None,
            description=dto.description,
            status=initial_status,
            deadline=dto.deadline,
            priority=dto.priority,
            assigned_investigator_id=dto.assigned_investigator_id,
            case_id=dto.case_id,
        )

        task.validar_restricoes(
            data_referencia=date.today(),
            limite_tarefas_ativas=3,
            tarefas_ativas_atuais=active_count,
        )

        self.task_repository.save(task)
        return task


class ListInvestigatorTasksUseCase:
    """Lists the tasks assigned to the investigator."""

    def __init__(self, task_repository: TaskRepository) -> None:
        self.task_repository = task_repository

    def execute(self, investigator_id: int) -> list[Task]:
        return self.task_repository.list_by_investigator(investigator_id)


class ListAllTasksUseCase:
    """Lists all registered tasks."""

    def __init__(self, task_repository: TaskRepository) -> None:
        self.task_repository = task_repository

    def execute(self) -> list[Task]:
        return self.task_repository.list_all()