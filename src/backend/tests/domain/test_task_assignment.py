from datetime import date

from app.domain.task import Task


def test_task_keeps_the_identifier_of_its_assigned_investigator():
    task = Task(
        task_id=1,
        description="Verificar local",
        status="Pendente",
        deadline=date(2026, 9, 30),
        priority="Alta",
    )

    assert task.assigned_investigator_id is None
