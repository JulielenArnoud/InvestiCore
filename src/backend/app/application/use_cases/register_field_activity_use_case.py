from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.application.ports.field_activity_repository import FieldActivityRepository
from app.domain.field_activity import FieldActivity
from app.application.dtos.task_dto import RegisterFieldActivityDTO
from app.domain.task_state import state_of


class RegisterFieldActivityUseCase:
    """
    UC10 – Register field activities / Issue #24
    Allows the investigator to record notes and time spent on a task.
    Prevents the same investigator from recording overlapping hours.
    """

    def __init__(self, task_repository: FieldActivityRepository):
        self.task_repository = task_repository

    def execute(
        self,
        task_id: int,
        investigator_id: int,
        dto: RegisterFieldActivityDTO,
    ) -> FieldActivityModel:
        """
        Runs the validations and the registration of the field activity:
        1. Checks whether the task exists and is assigned to the investigator.
        2. Checks the task status (it cannot be Completed or Cancelled).
        3. Validates the FieldActivity domain entity (end time > start time and calculates hours).
        4. Checks for and rejects the registration if there is a time overlap with another activity of the same investigator.
        5. Persists and returns the registered field activity.
        """
        # 1. Recuperar tarefa
        task = self.task_repository.get_task_by_id(task_id)
        if not task:
            raise ValueError("Tarefa não encontrada.")

        # Validação de atribuição
        if task.assigned_investigator_id != investigator_id:
            raise PermissionError("O investigador não tem permissão para registrar atividades nesta tarefa.")

        # 2. Validação do status da tarefa (UC10: tarefas concluídas ou canceladas não aceitam registros)
        if not state_of(task.status).accepts_activities:
            raise ValueError(f"Não é permitido registrar atividades em tarefas com status '{task.status}'.")

        # 3. Validação de domínio (end_time > start_time e cálculo de horas_spent)
        activity_domain = FieldActivity(
            activity_id=None,
            task_id=task_id,
            investigator_id=investigator_id,
            description=dto.description,
            activity_date=dto.activity_date,
            start_time=dto.start_time,
            end_time=dto.end_time,
            notes=dto.notes or "",
            location=dto.location or "",
        )

        # 4. Critério de aceite: O sistema recusa o registro de uma atividade que sobreponha o horário
        # de outra atividade do mesmo investigador (mesmo em tarefas ou casos diferentes).
        has_conflict = self.task_repository.check_time_conflict(
            investigator_id=investigator_id,
            activity_date=dto.activity_date,
            start_time=dto.start_time,
            end_time=dto.end_time,
        )
        if has_conflict:
            raise ValueError(
                "Conflito de horário: já existe uma atividade registrada para este investigador no período informado."
            )

        # 5. Persistência
        activity_model = FieldActivityModel(
            task_id=activity_domain.task_id,
            investigator_id=activity_domain.investigator_id,
            description=activity_domain.description,
            activity_date=activity_domain.activity_date,
            start_time=activity_domain.start_time,
            end_time=activity_domain.end_time,
            hours_spent=activity_domain.hours_spent,
            notes=activity_domain.notes,
            location=activity_domain.location,
        )

        return self.task_repository.save_activity(activity_model)
