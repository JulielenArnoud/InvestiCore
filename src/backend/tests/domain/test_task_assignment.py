from datetime import date, timedelta

from app.domain.task import Task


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