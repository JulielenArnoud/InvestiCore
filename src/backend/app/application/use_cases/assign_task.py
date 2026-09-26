"""Caso de uso: Assign Task (RF01 / UC01)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from app.application.ports.dossie_repository import DossieRepository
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

    dossie_id: UUID
    title: str
    description: str
    due_date: date
    requested_by_role: str
    priority: TaskPriority = TaskPriority.MEDIUM
    investigator_id: UUID | None = None


class AssignTaskUseCase:
    """Cria uma tarefa vinculada a um caso, atribuindo-a a um investigador
    ou deixando-a sem atribuição, conforme o UC01.
    """

    def __init__(self, task_repository: TaskRepository, dossie_repository: DossieRepository) -> None:
        self._task_repository = task_repository
        self._dossie_repository = dossie_repository

    def execute(self, input_data: AssignTaskInput) -> Task:
        # Checagem de perfil provisória, ver aviso na docstring de
        # UnauthorizedRoleError.
        if input_data.requested_by_role != HEAD_OF_INVESTIGATION_ROLE:
            raise UnauthorizedRoleError(
                "Somente o Chefe de Investigação pode atribuir tarefas."
            )

        # Cenário de erro do UC01: o caso informado não existe.
        dossie = self._dossie_repository.find_by_id(input_data.dossie_id)
        if dossie is None:
            raise ValueError("Caso (dossiê) não encontrado.")

        # Cenário de Exceção II: limite de tarefas ativas do investigador.
        if input_data.investigator_id is not None:
            active_count = self._task_repository.count_active_tasks_for_investigator(
                input_data.investigator_id
            )
            if active_count >= MAX_ACTIVE_TASKS_PER_INVESTIGATOR:
                raise InvestigatorAtCapacityError(
                    "O investigador selecionado já possui o número máximo de "
                    "tarefas ativas e está indisponível para uma nova atribuição."
                )

        # A validação da data limite (Cenário de Exceção I) acontece
        # dentro da própria entidade Task.
        task = Task(
            dossie_id=dossie.id,
            title=input_data.title,
            description=input_data.description,
            due_date=input_data.due_date,
            priority=input_data.priority,
            investigator_id=input_data.investigator_id,
        )
        self._task_repository.save(task)
        return task