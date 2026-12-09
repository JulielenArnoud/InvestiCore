from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_role
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.sqlalchemy_access_denied_log_repository import (
    AccessDeniedLogRepository,
)
from app.infrastructure.repositories.sqlalchemy_task_repository import TaskRepository
from app.application.use_cases.register_field_activity_use_case import (
    RegisterFieldActivityUseCase,
)
from app.application.use_cases.list_field_activities_use_case import (
    ListFieldActivitiesUseCase,
)
from app.application.use_cases.task_use_cases import (
    CreateTaskUseCase,
    ListAllTasksUseCase,
    ListInvestigatorTasksUseCase,
)
from app.application.dtos.task_dto import (
    CreateTaskDTO,
    TaskResponseDTO,
    RegisterFieldActivityDTO,
    FieldActivityResponseDTO,
)

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_repo(db: Annotated[Session, Depends(get_db)]) -> TaskRepository:
    """
    Dependency injection for the task repository.
    """
    return TaskRepository(db)


def get_register_activity_use_case(
    repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> RegisterFieldActivityUseCase:
    """
    Dependency injection for the field activity registration use case.
    """
    return RegisterFieldActivityUseCase(repo)


def get_create_task_use_case(
    repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> CreateTaskUseCase:
    """
    Dependency injection for the task creation use case.
    """
    return CreateTaskUseCase(repo)


def get_list_tasks_use_case(
    repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> ListInvestigatorTasksUseCase:
    """
    Dependency injection for the investigator task listing use case.
    """
    return ListInvestigatorTasksUseCase(repo)


def get_list_all_tasks_use_case(
    repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> ListAllTasksUseCase:
    """
    Dependency injection for the all-tasks listing use case.
    """
    return ListAllTasksUseCase(repo)


def get_list_activities_use_case(
    repo: Annotated[TaskRepository, Depends(get_task_repo)],
) -> ListFieldActivitiesUseCase:
    """
    Dependency injection for the field activity listing use case.
    """
    return ListFieldActivitiesUseCase(repo)


def _log_denied_task_access(db: Session, request: Request, user: UserModel) -> None:
    # Mesmo registro feito pelo require_role nas demais rotas protegidas.
    AccessDeniedLogRepository(db).append(
        user=user,
        method=request.method,
        path=request.url.path,
        required_roles=[Role.INVESTIGATOR.value],
    )


@router.post(
    "/",
    dependencies=[Depends(require_role(Role.HEAD_OF_INVESTIGATION))],
    response_model=TaskResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Criar tarefa (UC01)",
    description="Cria e vincula uma tarefa para um caso e investigador.",
)
def create_task(
    dto: CreateTaskDTO,
    use_case: Annotated[CreateTaskUseCase, Depends(get_create_task_use_case)],
):
    try:
        return use_case.execute(dto)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/",
    response_model=List[TaskResponseDTO],
    summary="Listar tarefas do investigador (UC20)",
    description="Retorna as tarefas atribuídas ao investigador ou todas se não filtrado.",
)
def list_tasks(
    current_user: Annotated[
        UserModel, Depends(require_role(Role.INVESTIGATOR, Role.HEAD_OF_INVESTIGATION))
    ],
    investigator_id: Annotated[int | None, Query(description="ID do investigador")] = None,
    use_case: Annotated[ListInvestigatorTasksUseCase, Depends(get_list_tasks_use_case)] = None,
    all_tasks_use_case: Annotated[
        ListAllTasksUseCase, Depends(get_list_all_tasks_use_case)
    ] = None,
):
    # O investigador só vê as próprias tarefas; o filtro por investigador
    # vale apenas para o Head of Investigation.
    if current_user.role is Role.INVESTIGATOR:
        investigator_id = current_user.id
    if investigator_id is not None:
        return use_case.execute(investigator_id=investigator_id)
    return all_tasks_use_case.execute()


@router.get(
    "/activities/my",
    response_model=List[FieldActivityResponseDTO],
    summary="Listar atividades do investigador (UC10)",
    description="Retorna todas as atividades de campo registradas pelo investigador.",
)
def list_my_activities(
    current_user: Annotated[UserModel, Depends(require_role(Role.INVESTIGATOR))],
    use_case: Annotated[ListFieldActivitiesUseCase, Depends(get_list_activities_use_case)],
):
    return use_case.by_investigator(current_user.id)


@router.get(
    "/{task_id}/activities",
    response_model=List[FieldActivityResponseDTO],
    summary="Listar atividades da tarefa (UC10 / Issue #24)",
    description="Retorna o histórico de atividades de campo de uma tarefa.",
)
def list_task_activities(
    task_id: Annotated[int, Path(description="ID da tarefa")],
    request: Request,
    current_user: Annotated[UserModel, Depends(require_role(Role.INVESTIGATOR))],
    use_case: Annotated[ListFieldActivitiesUseCase, Depends(get_list_activities_use_case)],
    db: Annotated[Session, Depends(get_db)],
):
    try:
        return use_case.by_task(task_id=task_id, investigator_id=current_user.id)
    except PermissionError as e:
        _log_denied_task_access(db, request, current_user)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/{task_id}/activities",
    response_model=FieldActivityResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar atividade de campo (UC10 / Issue #24)",
    description="Permite que o investigador registre notas e horas gastas. Recusa se houver sobreposição de horários.",
)
def register_activity(
    task_id: Annotated[int, Path(description="ID da tarefa")],
    dto: RegisterFieldActivityDTO,
    request: Request,
    current_user: Annotated[UserModel, Depends(require_role(Role.INVESTIGATOR))],
    use_case: Annotated[RegisterFieldActivityUseCase, Depends(get_register_activity_use_case)],
    db: Annotated[Session, Depends(get_db)],
):
    try:
        # O investigador vem do token de acesso, nunca de um parâmetro enviado
        # pelo cliente.
        return use_case.execute(
            task_id=task_id, investigator_id=current_user.id, dto=dto
        )
    except PermissionError as e:
        _log_denied_task_access(db, request, current_user)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except ValueError as e:
        detail_msg = str(e)
        # O status HTTP é escolhido pelo texto da mensagem do caso de uso; alterar
        # essas mensagens muda a resposta da API.
        if "não encontrada" in detail_msg.lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail_msg)
        if "conflito de horário" in detail_msg.lower():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail_msg)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail_msg)
