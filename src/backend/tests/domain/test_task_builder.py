from datetime import date
from uuid import uuid4
import pytest

from app.domain.task import Task, TaskBuilder, TaskPriority, TaskStatus


def test_task_builder_minimal():
    deadline = date(2026, 12, 31)
    task = (
        Task.builder()
        .with_description("Analisar dados financeiros")
        .with_deadline(deadline)
        .build()
    )

    assert task.description == "Analisar dados financeiros"
    assert task.title == "Analisar dados financeiros"
    assert task.deadline == deadline
    assert task.priority == TaskPriority.MEDIUM
    assert task.status == TaskStatus.UNASSIGNED
    assert task.assigned_investigator_id is None


def test_task_builder_full():
    dossier_id = uuid4()
    deadline = date(2026, 12, 31)
    task = (
        TaskBuilder()
        .with_id(42)
        .with_title("  Título Específico  ")
        .with_description("  Descrição Detalhada  ")
        .with_deadline(deadline)
        .with_priority(TaskPriority.HIGH)
        .with_investigator(10)
        .with_case(5)
        .with_dossier(dossier_id)
        .with_status(TaskStatus.IN_PROGRESS)
        .build()
    )

    assert task.id == 42
    assert task.title == "Título Específico"
    assert task.description == "Descrição Detalhada"
    assert task.deadline == deadline
    assert task.priority == TaskPriority.HIGH
    assert task.assigned_investigator_id == 10
    assert task.case_id == 5
    assert task.dossier_id == dossier_id
    assert task.status == TaskStatus.IN_PROGRESS


def test_task_builder_semantic_methods():
    dossier_id = uuid4()
    deadline = date(2026, 12, 31)
    
    # Demonstra os métodos de domínio semânticos:
    # .as_urgent(), .assign_to(), .for_dossier(), .for_case()
    task = (
        Task.builder()
        .with_title("Perícia Forense em Aparelho")
        .with_deadline(deadline)
        .as_urgent()
        .assign_to(investigator_id=7)
        .for_dossier(dossier_id)
        .for_case(12)
        .build()
    )

    assert task.title == "Perícia Forense em Aparelho"
    assert task.priority == TaskPriority.HIGH
    assert task.assigned_investigator_id == 7
    # Status ajustado automaticamente para PENDING por ter investigador atribuído
    assert task.status == TaskStatus.PENDING
    assert task.dossier_id == dossier_id
    assert task.case_id == 12


def test_task_builder_requires_deadline():
    builder = Task.builder().with_description("Sem prazo")
    with pytest.raises(ValueError, match="A data limite da tarefa é obrigatória."):
        builder.build()


def test_task_builder_requires_title_or_description():
    deadline = date(2026, 12, 31)
    builder = Task.builder().with_deadline(deadline)
    with pytest.raises(ValueError, match="A tarefa deve ter ao menos título ou descrição informados."):
        builder.build()


def test_task_builder_rejects_empty_title():
    builder = Task.builder()
    with pytest.raises(ValueError, match="O título da tarefa não pode ser vazio."):
        builder.with_title("   ")
