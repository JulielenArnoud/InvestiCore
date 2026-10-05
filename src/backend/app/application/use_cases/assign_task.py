"""Caso de uso: Assign Task (RF01 / UC01)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from app.application.ports.dossier_repository import DossierRepository
from app.application.ports.task_repository import TaskRepository
from app.domain.task import MAX_ACTIVE_TASKS_PER_INVESTIGATOR, Task, TaskPriority

HEAD_OF_INVESTIGATION_ROLE = "head_of_investigation"


class UnauthorizedRoleError(Exception):
    """Levantada quando quem chama não tem o perfil Chefe de Investigação.

    Esta é uma checagem provisória baseada em um campo enviado pelo
    cliente (requested_by_role), não em autenticação de verdade. O
    controle de acesso real (RBAC/ABAC) é escopo da Issue 17, que
    ainda não foi implementada. Quando ela existir, esta checagem
    deve ser substituída pela identidade do usuário autenticado.
    """


class InvestigatorAtCapacityError(Exception):
    """Levantada quando o investigador já tem 3 tarefas ativas.

    Corresponde ao Cenário de Exceção II do UC01.
    """


@dataclass
class AssignTaskInput:
    """Dados necessários para criar (e opcionalmente atribuir) uma tarefa."""

    dossier_id: UUID
    title: str
    description: str
    due_date: date
    requested_by_role: str
    priority: TaskPriority = TaskPriority.MEDIUM
    investigator_id: int | None = None


class AssignTaskUseCase:
    """Cria uma tarefa vinculada a um caso, atribuindo-a a um investigador
    ou deixando-a sem atribuição, conforme o UC01.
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

        task.validar_restricoes(
            data_referencia=date.today(),
            limite_tarefas_ativas=MAX_ACTIVE_TASKS_PER_INVESTIGATOR,
            tarefas_ativas_atuais=active_count,
        )

        self._task_repository.save(task)
        return task