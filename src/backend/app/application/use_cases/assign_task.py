"""Use case: Assign Task (RF01 / UC01)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from app.application.ports.dossier_repository import DossierRepository
from app.application.ports.task_repository import TaskRepository
from app.domain.task import MAX_ACTIVE_TASKS_PER_INVESTIGATOR, Task, TaskPriority

HEAD_OF_INVESTIGATION_ROLE = "head_of_investigation"


class UnauthorizedRoleError(Exception):
    """Raised when the caller does not have the Head of Investigation role.

    This is a provisional check based on a field sent by the
    client (requested_by_role), not on real authentication. The
    actual access control (RBAC/ABAC) is in the scope of Issue 17, which
    has not been implemented yet. Once it exists, this check
    should be replaced by the identity of the authenticated user.
    """


class InvestigatorAtCapacityError(Exception):
    """Raised when the investigator already has 3 active tasks.

    Corresponds to Exception Scenario II of UC01.
    """


@dataclass
class AssignTaskInput:
    """Data required to create (and optionally assign) a task."""

    dossier_id: UUID
    title: str
    description: str
    due_date: date
    requested_by_role: str
    priority: TaskPriority = TaskPriority.MEDIUM
    investigator_id: int | None = None


class AssignTaskUseCase:
    """Creates a task linked to a case, assigning it to an investigator
    or leaving it unassigned, according to UC01.
    """

    def __init__(
        self,
        task_repository: TaskRepository,
        dossier_repository: DossierRepository,
    ) -> None:
        self._task_repository = task_repository
        self._dossier_repository = dossier_repository

    def execute(self, input_data: AssignTaskInput) -> Task:
        if input_data.requested_by_role != HEAD_OF_INVESTIGATION_ROLE:
            raise UnauthorizedRoleError(
                "Somente o Chefe de Investigação pode atribuir tarefas."
            )

        dossier = self._dossier_repository.find_by_id(input_data.dossier_id)
        if dossier is None:
            raise ValueError("Caso (dossiê) não encontrado.")

        active_count = 0
        if input_data.investigator_id is not None:
            active_count = (
                self._task_repository.count_active_tasks_for_investigator(
                    input_data.investigator_id
                )
            )
            if active_count >= MAX_ACTIVE_TASKS_PER_INVESTIGATOR:
                raise InvestigatorAtCapacityError(
                    "O investigador selecionado já possui o número máximo de "
                    "tarefas ativas e está indisponível para uma nova atribuição."
                )

        task = Task(
            dossier_id=dossier.id,
            title=input_data.title,
            description=input_data.description,
            due_date=input_data.due_date,
            priority=input_data.priority,
            investigator_id=input_data.investigator_id,
        )
        # A tarefa herda o caso aberto junto com o dossiê (usado em despesas e relatórios).
        task.case_id = getattr(dossier, "case_id", None)

        task.validar_restricoes(
            data_referencia=date.today(),
            limite_tarefas_ativas=MAX_ACTIVE_TASKS_PER_INVESTIGATOR,
            tarefas_ativas_atuais=active_count,
        )

        self._task_repository.save(task)
        return task