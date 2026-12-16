from datetime import date, timedelta

from app.domain.task import Task, TaskStatus


def test_task_keeps_the_identifier_of_its_assigned_investigator():
    investigator_id = 42

    task = Task(
        task_id=1,
        description="Verificar local",
        status="Pendente",
        deadline=date.today() + timedelta(days=1),
        priority="Alta",
        assigned_investigator_id=investigator_id,
    )

    assert task.assigned_investigator_id == investigator_id


def test_task_moves_through_report_approval_workflow():
    task = Task(
        task_id=2,
        description="Relatório de diligência",
        status=TaskStatus.IN_PROGRESS,
        deadline=date.today() + timedelta(days=1),
        assigned_investigator_id=42,
    )

    task.submit_for_approval()
    assert task.status is TaskStatus.AWAITING_APPROVAL

    task.return_for_revision()
    assert task.status is TaskStatus.IN_PROGRESS

    task.submit_for_approval()
    task.complete_after_approval()
    assert task.status is TaskStatus.COMPLETED


def test_task_cannot_be_submitted_for_approval_when_not_in_progress():
    task = Task(
        task_id=3,
        description="Tarefa pendente",
        status=TaskStatus.PENDING,
        deadline=date.today() + timedelta(days=1),
        assigned_investigator_id=42,
    )

    try:
        task.submit_for_approval()
    except ValueError as error:
        assert "em andamento" in str(error).lower()
    else:
        raise AssertionError("tarefa pendente não deveria ser submetida")
