from typing import List, Optional
from datetime import date

from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.repositories.task_repository import TaskRepository
from app.domain.task import Task
from app.application.dtos.task_dto import CreateTaskDTO


class CreateTaskUseCase:
    """
    UC01 – Atribuir Tarefas
    Cria uma tarefa, valida regras de domínio e persiste no banco de dados.
    """

    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository

    def execute(self, dto: CreateTaskDTO) -> TaskModel:
        # Validação de regras usando o domínio
        initial_status = "Pendente" if dto.assigned_investigator_id else "Não Atribuída"
        active_count = 0
        if dto.assigned_investigator_id:
            active_count = self.task_repository.count_active_tasks(dto.assigned_investigator_id)

        task_domain = Task(
            task_id=None,
            description=dto.description,
            status=initial_status,
            deadline=dto.deadline,
            priority=dto.priority,
            assigned_investigator_id=dto.assigned_investigator_id,
            case_id=dto.case_id,
        )

        task_domain.validar_restricoes(
            data_referencia=date.today(),
            limite_tarefas_ativas=3,
            tarefas_ativas_atuais=active_count,
        )

        task_model = TaskModel(
            description=task_domain.description,
            status=task_domain.status,
            deadline=task_domain.deadline,
            priority=task_domain.priority,
            assigned_investigator_id=task_domain.assigned_investigator_id,
            case_id=task_domain.case_id,
        )
        return self.task_repository.save_task(task_model)


class ListInvestigatorTasksUseCase:
    """
    UC20 – Visualizar Tarefas
    Recupera as tarefas atribuídas ao investigador autenticado.
    """

    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository

    def execute(self, investigator_id: int) -> List[TaskModel]:
        return self.task_repository.get_tasks_by_investigator(investigator_id)
