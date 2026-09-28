from datetime import date, time
from typing import List, Optional

from sqlalchemy.orm import Session

from app.domain.task import Task
from app.infrastructure.database.models.field_activity_model import (
    FieldActivityModel,
)
from app.infrastructure.database.models.task_model import TaskModel


class TaskRepository:
    """Adaptador SQLAlchemy para tarefas e atividades de campo."""

    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _to_domain(model: TaskModel) -> Task:
        return Task(
            task_id=model.id,
            description=model.description,
            status=model.status,
            deadline=model.deadline,
            priority=model.priority,
            assigned_investigator_id=model.assigned_investigator_id,
            case_id=model.case_id,
        )

    def save(self, task: Task) -> Task:
        """Persiste a tarefa e atualiza seu ID inteiro gerado pelo banco."""
        model = (
            self.db.get(TaskModel, task.task_id)
            if task.task_id is not None
            else None
        )

        if model is None:
            model = TaskModel()

        model.description = task.description
        model.status = str(task.status)
        model.deadline = task.deadline
        model.priority = str(task.priority)
        model.assigned_investigator_id = task.assigned_investigator_id
        model.case_id = task.case_id

        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)

        task.task_id = model.id
        return task

    def find_by_id(self, task_id: int) -> Optional[Task]:
        model = self.db.get(TaskModel, task_id)
        return self._to_domain(model) if model is not None else None

    def count_active_tasks_for_investigator(self, investigator_id: int) -> int:
        return self.count_active_tasks(investigator_id)

    def count_active_tasks(self, investigator_id: int) -> int:
        return (
            self.db.query(TaskModel)
            .filter(
                TaskModel.assigned_investigator_id == investigator_id,
                TaskModel.status.in_(["Pendente", "Em andamento"]),
            )
            .count()
        )

    def list_by_investigator(self, investigator_id: int) -> list[Task]:
        models = self.get_tasks_by_investigator(investigator_id)
        return [self._to_domain(model) for model in models]

    def list_all(self) -> list[Task]:
        models = self.db.query(TaskModel).order_by(TaskModel.id).all()
        return [self._to_domain(model) for model in models]

    def get_task_by_id(self, task_id: int) -> Optional[TaskModel]:
        """Método usado pelo caso de uso de atividade de campo."""
        return self.db.get(TaskModel, task_id)

    def get_tasks_by_investigator(
        self,
        investigator_id: int,
    ) -> List[TaskModel]:
        return (
            self.db.query(TaskModel)
            .filter(TaskModel.assigned_investigator_id == investigator_id)
            .all()
        )

    def save_task(self, task_model: TaskModel) -> TaskModel:
        """Compatibilidade com código legado que salva diretamente o modelo."""
        self.db.add(task_model)
        self.db.commit()
        self.db.refresh(task_model)
        return task_model

    def get_activities_by_investigator_and_date(
        self,
        investigator_id: int,
        activity_date: date,
    ) -> List[FieldActivityModel]:
        return (
            self.db.query(FieldActivityModel)
            .filter(
                FieldActivityModel.investigator_id == investigator_id,
                FieldActivityModel.activity_date == activity_date,
            )
            .all()
        )

    def check_time_conflict(
        self,
        investigator_id: int,
        activity_date: date,
        start_time: time,
        end_time: time,
    ) -> bool:
        activities = self.get_activities_by_investigator_and_date(
            investigator_id=investigator_id,
            activity_date=activity_date,
        )
        return any(
            activity.start_time < end_time
            and start_time < activity.end_time
            for activity in activities
        )


    def get_activities_by_task(
        self,
        task_id: int,
    ) -> List[FieldActivityModel]:
        return (
            self.db.query(FieldActivityModel)
            .filter(FieldActivityModel.task_id == task_id)
            .order_by(FieldActivityModel.activity_date.desc(), FieldActivityModel.start_time.desc())
            .all()
        )

    def get_activities_by_investigator(
        self,
        investigator_id: int,
    ) -> List[FieldActivityModel]:
        return (
            self.db.query(FieldActivityModel)
            .filter(FieldActivityModel.investigator_id == investigator_id)
            .order_by(FieldActivityModel.activity_date.desc(), FieldActivityModel.start_time.desc())
            .all()
        )

    def save_activity(
        self,
        activity_model: FieldActivityModel,
    ) -> FieldActivityModel:
        self.db.add(activity_model)
        self.db.commit()
        self.db.refresh(activity_model)
        return activity_model