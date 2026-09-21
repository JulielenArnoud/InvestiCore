from datetime import date, time
from typing import List, Optional
from sqlalchemy.orm import Session

from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel


class TaskRepository:
    """
    Repositório para operações de persistência de Tarefas e Atividades de Campo.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_task_by_id(self, task_id: int) -> Optional[TaskModel]:
        """
        Recupera uma tarefa pelo seu identificador primário.
        """
        return self.db.query(TaskModel).filter(TaskModel.id == task_id).first()

    def get_tasks_by_investigator(self, investigator_id: int) -> List[TaskModel]:
        """
        Recupera todas as tarefas atribuídas a um investigador.
        """
        return (
            self.db.query(TaskModel)
            .filter(TaskModel.assigned_investigator_id == investigator_id)
            .all()
        )

    def count_active_tasks(self, investigator_id: int) -> int:
        """
        Conta quantas tarefas ativas (Pendente / Em andamento) o investigador possui.
        """
        return (
            self.db.query(TaskModel)
            .filter(
                TaskModel.assigned_investigator_id == investigator_id,
                TaskModel.status.in_(["Pendente", "Em andamento"]),
            )
            .count()
        )

    def save_task(self, task_model: TaskModel) -> TaskModel:
        """
        Persiste ou atualiza uma tarefa.
        """
        self.db.add(task_model)
        self.db.commit()
        self.db.refresh(task_model)
        return task_model

    def get_activities_by_investigator_and_date(
        self, investigator_id: int, activity_date: date
    ) -> List[FieldActivityModel]:
        """
        Recupera todas as atividades registradas pelo investigador em uma data específica.
        Utilizado para verificação de sobreposição de horários (UC10).
        """
        return (
            self.db.query(FieldActivityModel)
            .filter(
                FieldActivityModel.investigator_id == investigator_id,
                FieldActivityModel.activity_date == activity_date,
            )
            .all()
        )

    def check_time_conflict(
        self, investigator_id: int, activity_date: date, start_time: time, end_time: time
    ) -> bool:
        """
        Verifica se o investigador já possui uma atividade que sobrepõe o horário informado.
        Dois intervalos [A_inicio, A_fim) e [B_inicio, B_fim) sobrepõem se:
        A_inicio < B_fim e B_inicio < A_fim.
        """
        existing_activities = self.get_activities_by_investigator_and_date(
            investigator_id=investigator_id, activity_date=activity_date
        )
        for act in existing_activities:
            if act.start_time < end_time and start_time < act.end_time:
                return True
        return False

    def save_activity(self, activity_model: FieldActivityModel) -> FieldActivityModel:
        """
        Salva o registro de atividade de campo no banco de dados.
        """
        self.db.add(activity_model)
        self.db.commit()
        self.db.refresh(activity_model)
        return activity_model
