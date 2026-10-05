"""Rotas HTTP de Tarefa (RF01 / UC01)."""

from __future__ import annotations

from functools import lru_cache
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.application.ports.dossier_repository import DossierRepository
from app.application.ports.task_repository import TaskRepository
from app.application.use_cases.assign_task import (
    AssignTaskInput,
    AssignTaskUseCase,
    InvestigatorAtCapacityError,
    UnauthorizedRoleError,
)
from app.infrastructure.repositories.in_memory_task_repository import InMemoryTaskRepository
from app.presentation.api.v1.dossiers import get_dossier_repository
from app.presentation.api.v1.schemas.task_schema import AssignTaskBody, TaskResponse

router = APIRouter(prefix="/task-assignments", tags=["Tasks"])


@lru_cache
def get_task_repository() -> TaskRepository:
    """Fornece o repositório de tarefas usado pela API.

    Mesmo padrão dos outros repositórios em memória, uma única
    instância por processo até existir um banco de dados de verdade.
    """

    return InMemoryTaskRepository()


@router.post(
    "",
    dependencies=[Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar e atribuir (ou não) uma tarefa a um investigador",
)
def assign_task(
    body: AssignTaskBody,
    task_repository: TaskRepository = Depends(get_task_repository),
    dossier_repository: DossierRepository = Depends(get_dossier_repository),
) -> TaskResponse:
    use_case = AssignTaskUseCase(task_repository, dossier_repository)
    try:
        task = use_case.execute(
            AssignTaskInput(
                dossier_id=body.dossier_id,
                title=body.title,
                description=body.description,
                due_date=body.due_date,
                priority=body.priority,
                investigator_id=body.investigator_id,
                requested_by_role=body.requested_by_role,
            )
        )
    except UnauthorizedRoleError as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    except InvestigatorAtCapacityError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

    return TaskResponse.from_entity(task)


@router.get(
    "",
    dependencies=[Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    response_model=list[TaskResponse],
    summary="Listar tarefas registradas",
)
def list_tasks(
    investigator_id: UUID | None = None,
    task_repository: TaskRepository = Depends(get_task_repository),
) -> list[TaskResponse]:
    if investigator_id is not None:
        tasks = task_repository.list_by_investigator(investigator_id)
    else:
        tasks = task_repository.list_all()
    return [TaskResponse.from_entity(task) for task in tasks]


@router.get(
    "/{task_id}",
    dependencies=[Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    response_model=TaskResponse,
    summary="Consultar uma tarefa",
)
def get_task(
    task_id: UUID,
    task_repository: TaskRepository = Depends(get_task_repository),
) -> TaskResponse:
    task = task_repository.find_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tarefa não encontrada.")
    return TaskResponse.from_entity(task)