from datetime import date, time
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.session import get_db
from app.infrastructure.database.models.access_denied_log_model import AccessDeniedLogModel
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.repositories.sqlalchemy_task_repository import TaskRepository
from app.application.use_cases.register_field_activity_use_case import (
    RegisterFieldActivityUseCase,
)
from app.application.dtos.task_dto import RegisterFieldActivityDTO
from app.domain.task import Task
from app.domain.field_activity import FieldActivity
from app.main import app


@pytest.fixture
def db_session():
    """
    Creates an isolated in-memory SQLite session for the tests.
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()

    # Criação de dados de suporte
    case1 = CaseModel(
        id=1,
        title="Caso Alfa - Investigação Corporativa",
        opening_date=date(2026, 1, 1),
        client_id=10,
    )
    case2 = CaseModel(
        id=2,
        title="Caso Beta - Monitoramento",
        opening_date=date(2026, 2, 1),
        client_id=11,
    )
    session.add_all([case1, case2])
    session.commit()

    # Criação de tarefas de teste
    task1 = TaskModel(
        id=1,
        description="Vigilância no ponto A",
        status="Em andamento",
        deadline=date(2026, 12, 31),
        priority="Alta",
        case_id=1,
        assigned_investigator_id=100,  # Investigador 100
    )
    task2 = TaskModel(
        id=2,
        description="Entrevista com testemunha no ponto B (Outro caso)",
        status="Em andamento",
        deadline=date(2026, 12, 31),
        priority="Média",
        case_id=2,
        assigned_investigator_id=100,  # Mesmo investigador 100 em outro caso
    )
    task_other_investigator = TaskModel(
        id=3,
        description="Diligência independente",
        status="Em andamento",
        deadline=date(2026, 12, 31),
        priority="Baixa",
        case_id=1,
        assigned_investigator_id=200,  # Outro investigador 200
    )
    session.add_all([task1, task2, task_other_investigator])
    session.commit()

    yield session
    session.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    # Usuário autenticado: investigador 100, dono das tarefas 1 e 2.
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=100,
        email="investigador100@investicore.dev",
        role=Role.INVESTIGATOR,
    )
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ==========================================
# TESTES DE DOMÍNIO (Task & FieldActivity)
# ==========================================

def test_task_domain_methods():
    """
    Tests methods from the UML table of the Task entity:
    - criarTarefa(dadosTarefa)
    - criarTarefa(dados, idInv, status)
    - setStatus(status)
    - validarRestricoes(data, escala)
    """
    dados = {
        "description": "Campana noturna",
        "deadline": date(2026, 10, 15),
        "priority": "Alta",
    }
    t1 = Task.criar_tarefa(dados)
    assert t1.description == "Campana noturna"
    assert t1.status == "Não Atribuída"

    t2 = Task.criar_tarefa_com_investigador(dados, id_inv=5, status="Pendente")
    assert t2.assigned_investigator_id == 5
    assert t2.status == "Pendente"

    t2.set_status("Em andamento")
    assert t2.status == "Em andamento"

    # Validação de restrições de data
    with pytest.raises(ValueError, match="A data limite não pode ser anterior"):
        t2.validar_restricoes(data_referencia=date(2026, 12, 1))

    # Validação de limite de tarefas ativas
    with pytest.raises(ValueError, match="limite de tarefas ativas"):
        t2.validar_restricoes(data_referencia=date(2026, 10, 1), limite_tarefas_ativas=3, tarefas_ativas_atuais=3)


def test_field_activity_domain_calculation_and_overlap():
    """
    Tests notes, hour calculation and the overlap detection method.
    """
    act = FieldActivity(
        activity_id=1,
        task_id=1,
        investigator_id=100,
        description="Monitoramento externo",
        activity_date=date(2026, 9, 21),
        start_time=time(14, 0),
        end_time=time(16, 30),
        notes="Suspeito visto entrando no prédio.",
        location="Av. Principal, 100",
    )
    # 2 horas e 30 minutos = 2.5 horas
    assert act.hours_spent == 2.5
    assert act.notes == "Suspeito visto entrando no prédio."

    # Sobreposições no mesmo dia:
    # 1. Sobreposição total / contida (14:30 às 15:30) -> Conflito
    assert act.verificar_sobreposicao(date(2026, 9, 21), time(14, 30), time(15, 30)) is True
    # 2. Sobreposição parcial no início (13:30 às 14:30) -> Conflito
    assert act.verificar_sobreposicao(date(2026, 9, 21), time(13, 30), time(14, 30)) is True
    # 3. Sobreposição parcial no fim (16:00 às 17:00) -> Conflito
    assert act.verificar_sobreposicao(date(2026, 9, 21), time(16, 0), time(17, 0)) is True
    # 4. Horários adjacentes (termina às 14:00 ou começa às 16:30) -> Não conflita
    assert act.verificar_sobreposicao(date(2026, 9, 21), time(12, 0), time(14, 0)) is False
    assert act.verificar_sobreposicao(date(2026, 9, 21), time(16, 30), time(18, 0)) is False
    # 5. Outro dia no mesmo horário -> Não conflita
    assert act.verificar_sobreposicao(date(2026, 9, 22), time(14, 0), time(16, 30)) is False


def test_field_activity_domain_invalid_times():
    """
    Validates that the end time must be later than the start time.
    """
    with pytest.raises(ValueError, match="horário final deve ser posterior"):
        FieldActivity(
            activity_id=1,
            task_id=1,
            investigator_id=100,
            description="Teste horário inválido",
            activity_date=date(2026, 9, 21),
            start_time=time(16, 0),
            end_time=time(15, 0),
        )


# ==========================================
# TESTES DE CASO DE USO (UC10 / Issue #24)
# ==========================================

def test_register_activity_success(db_session):
    """
    Checks the successful registration of a field activity with notes and calculated hours.
    """
    repo = TaskRepository(db_session)
    use_case = RegisterFieldActivityUseCase(repo)

    dto = RegisterFieldActivityDTO(
        description="Campana no portão principal",
        activity_date=date(2026, 9, 21),
        start_time=time(8, 0),
        end_time=time(12, 0),
        notes="Tiradas 15 fotos da movimentação.",
        location="Portão A",
    )
    activity = use_case.execute(task_id=1, investigator_id=100, dto=dto)

    # Entidade de dominio usa activity_id (o ID gerado pelo banco).
    assert activity.activity_id is not None
    assert activity.hours_spent == 4.0
    assert activity.notes == "Tiradas 15 fotos da movimentação."
    assert activity.task_id == 1


def test_register_activity_rejects_overlapping_times_same_task(db_session):
    """
    Acceptance Criterion: The system rejects the registration of an activity that
    overlaps the time of another activity of the same investigator in the same task.
    """
    repo = TaskRepository(db_session)
    use_case = RegisterFieldActivityUseCase(repo)

    # Registro 1: das 09:00 às 11:00
    dto1 = RegisterFieldActivityDTO(
        description="Primeira ronda",
        activity_date=date(2026, 9, 21),
        start_time=time(9, 0),
        end_time=time(11, 0),
    )
    use_case.execute(task_id=1, investigator_id=100, dto=dto1)

    # Registro 2: das 10:30 às 12:30 (sobrepõe 30 min)
    dto2 = RegisterFieldActivityDTO(
        description="Segunda ronda conflitante",
        activity_date=date(2026, 9, 21),
        start_time=time(10, 30),
        end_time=time(12, 30),
    )

    with pytest.raises(ValueError, match="Conflito de horário"):
        use_case.execute(task_id=1, investigator_id=100, dto=dto2)


def test_register_activity_rejects_overlapping_times_across_two_different_cases(db_session):
    """
    Specific Criterion: Prevent the same investigator from recording overlapping hours in two cases at the same time!
    - Task 1 is in Case 1
    - Task 2 is in Case 2
    """
    repo = TaskRepository(db_session)
    use_case = RegisterFieldActivityUseCase(repo)

    # Investigador 100 registra atividade na Tarefa 1 (Caso 1) das 14:00 às 17:00
    dto_case1 = RegisterFieldActivityDTO(
        description="Perseguição veicular Caso 1",
        activity_date=date(2026, 9, 21),
        start_time=time(14, 0),
        end_time=time(17, 0),
        notes="Acompanhamento do alvo até o estacionamento",
    )
    use_case.execute(task_id=1, investigator_id=100, dto=dto_case1)

    # Mesmo investigador 100 tenta registrar na Tarefa 2 (Caso 2) das 15:00 às 16:00
    dto_case2 = RegisterFieldActivityDTO(
        description="Entrevista simultânea no Caso 2",
        activity_date=date(2026, 9, 21),
        start_time=time(15, 0),
        end_time=time(16, 0),
        notes="Tentativa em dois casos ao mesmo tempo",
    )

    with pytest.raises(ValueError, match="Conflito de horário"):
        use_case.execute(task_id=2, investigator_id=100, dto=dto_case2)


def test_different_investigators_can_have_same_time_window(db_session):
    """
    Ensures that another investigator (e.g., ID 200) CAN register an activity
    in the same time slot in which investigator 100 is working.
    """
    repo = TaskRepository(db_session)
    use_case = RegisterFieldActivityUseCase(repo)

    dto1 = RegisterFieldActivityDTO(
        description="Trabalho do Investigador 100",
        activity_date=date(2026, 9, 21),
        start_time=time(14, 0),
        end_time=time(17, 0),
    )
    use_case.execute(task_id=1, investigator_id=100, dto=dto1)

    dto2 = RegisterFieldActivityDTO(
        description="Trabalho do Investigador 200",
        activity_date=date(2026, 9, 21),
        start_time=time(14, 0),
        end_time=time(17, 0),
    )
    # Deve registrar sem erro
    act2 = use_case.execute(task_id=3, investigator_id=200, dto=dto2)
    assert act2.investigator_id == 200


# ==========================================
# TESTES DE INTEGRAÇÃO / API FASTAPI
# ==========================================

def test_api_register_activity_and_conflict_response(client):
    """
    Tests the HTTP route POST /api/v1/tasks/{task_id}/activities
    - 201 Created on the first one
    - 409 Conflict on the overlap
    """
    payload1 = {
        "description": "Vigilância matutina",
        "activity_date": "2026-09-25",
        "start_time": "08:00:00",
        "end_time": "12:00:00",
        "notes": "Registro de placas dos veículos",
        "location": "Rua X",
    }
    resp1 = client.post("/api/v1/tasks/1/activities", json=payload1)
    assert resp1.status_code == 201
    data1 = resp1.json()
    assert data1["hours_spent"] == 4.0
    assert data1["notes"] == "Registro de placas dos veículos"

    # Segunda tentativa sobreposta (11:00 às 13:00) -> 409 Conflict
    payload2 = {
        "description": "Tentativa com conflito",
        "activity_date": "2026-09-25",
        "start_time": "11:00:00",
        "end_time": "13:00:00",
        "notes": "Tentativa sobreposta",
    }
    resp2 = client.post("/api/v1/tasks/1/activities", json=payload2)
    assert resp2.status_code == 409
    assert "Conflito de horário" in resp2.json()["detail"]


def test_api_register_activity_unauthorized_investigator(client, db_session):
    """
    Investigator trying to register an activity on a task that belongs to another one.
    Returns 403 Forbidden and records the attempt, even when the other investigator's
    id is sent in the URL.
    """
    payload = {
        "description": "Intrusão em tarefa alheia",
        "activity_date": "2026-09-25",
        "start_time": "14:00:00",
        "end_time": "15:00:00",
    }
    # Tarefa 3 está atribuída ao investigador 200; o investigador 100 (logado)
    # tenta se passar por ele informando o id na URL.
    resp = client.post("/api/v1/tasks/3/activities?investigator_id=200", json=payload)
    assert resp.status_code == 403

    entries = db_session.execute(select(AccessDeniedLogModel)).scalars().all()
    assert len(entries) == 1
    assert entries[0].user_email == "investigador100@investicore.dev"
    assert entries[0].path == "/api/v1/tasks/3/activities"


def test_api_list_task_and_investigator_activities(client):
    """
    Testa a listagem de atividades por tarefa e por investigador.
    """
    payload = {
        "description": "Atividade de teste para listagem",
        "activity_date": "2026-09-20",
        "start_time": "10:00:00",
        "end_time": "12:00:00",
        "notes": "Notas da listagem",
        "location": "Local Alfa",
    }
    create_resp = client.post("/api/v1/tasks/1/activities", json=payload)
    assert create_resp.status_code == 201

    # Listar por tarefa
    task_resp = client.get("/api/v1/tasks/1/activities")
    assert task_resp.status_code == 200
    task_activities = task_resp.json()
    assert any(a["description"] == "Atividade de teste para listagem" for a in task_activities)

    # Listar por investigador
    my_resp = client.get("/api/v1/tasks/activities/my")
    assert my_resp.status_code == 200
    my_activities = my_resp.json()
    assert any(a["description"] == "Atividade de teste para listagem" for a in my_activities)


def test_api_list_tasks_returns_only_the_authenticated_investigator_tasks(client):
    """
    The investigator only sees their own tasks, even when another
    investigator's id is sent in the URL.
    """
    resp = client.get("/api/v1/tasks/?investigator_id=200")
    assert resp.status_code == 200
    task_ids = {task["id"] for task in resp.json()}
    assert task_ids == {1, 2}


def test_api_list_activities_of_another_investigator_task_is_forbidden(client, db_session):
    """
    The investigator cannot list the activities of a task assigned to another
    investigator. Returns 403 Forbidden and records the attempt.
    """
    resp = client.get("/api/v1/tasks/3/activities")
    assert resp.status_code == 403

    entries = db_session.execute(select(AccessDeniedLogModel)).scalars().all()
    assert len(entries) == 1
    assert entries[0].path == "/api/v1/tasks/3/activities"


def test_api_list_activities_of_missing_task_returns_404(client):
    """
    Listing the activities of a task that does not exist returns 404.
    """
    resp = client.get("/api/v1/tasks/999/activities")
    assert resp.status_code == 404


def test_api_my_activities_ignores_investigator_id_in_url(client, db_session):
    """
    The investigator's history only contains their own activities; the
    investigator_id sent in the URL is ignored.
    """
    # Atividade do investigador 200 registrada diretamente pelo caso de uso.
    use_case = RegisterFieldActivityUseCase(TaskRepository(db_session))
    use_case.execute(
        task_id=3,
        investigator_id=200,
        dto=RegisterFieldActivityDTO(
            description="Atividade do investigador 200",
            activity_date=date(2026, 9, 22),
            start_time=time(9, 0),
            end_time=time(10, 0),
        ),
    )

    resp = client.get("/api/v1/tasks/activities/my?investigator_id=200")
    assert resp.status_code == 200
    assert all(a["investigator_id"] == 100 for a in resp.json())
    assert not any(a["description"] == "Atividade do investigador 200" for a in resp.json())
