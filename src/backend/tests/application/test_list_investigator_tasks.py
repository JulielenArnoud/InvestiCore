from datetime import date

from app.application.use_cases.task_use_cases import ListInvestigatorTasksUseCase
from app.domain.task import Task


class FakeTaskRepository:
    def __init__(self, tasks: list[Task]):
        self._tasks = tasks

    def list_by_investigator(self, investigator_id: int) -> list[Task]:
        return [
            task
            for task in self._tasks
            if task.assigned_investigator_id == investigator_id
        ]


def test_list_investigator_tasks_excludes_tasks_assigned_to_other_investigators():
    own_task = Task(
        task_id=1,
        description="Entrevistar testemunha",
        status="Pendente",
        deadline=date(2026, 9, 30),
        priority="Alta",
        assigned_investigator_id=10,
    )
    other_investigator_task = Task(
        task_id=2,
        description="Analisar imagens",
        status="Em andamento",
        deadline=date(2026, 10, 2),
        priority="Média",
        assigned_investigator_id=20,
    )
    use_case = ListInvestigatorTasksUseCase(
        FakeTaskRepository([own_task, other_investigator_task])
    )

    tasks = use_case.execute(investigator_id=10)

    assert [task.task_id for task in tasks] == [1]
