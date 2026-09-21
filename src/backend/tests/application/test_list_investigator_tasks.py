from datetime import date

from app.application.list_investigator_tasks import ListInvestigatorTasks
from app.domain.task import Task


class InMemoryTaskRepository:
    def __init__(self, tasks: list[Task]):
        self._tasks = tasks

    def list_all(self) -> list[Task]:
        return list(self._tasks)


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
    use_case = ListInvestigatorTasks(
        task_repository=InMemoryTaskRepository([own_task, other_investigator_task])
    )

    tasks = use_case.execute(authenticated_investigator_id=10)

    print("Investigador autenticado: 10")
    print("Tarefas disponiveis: [1, 2]")
    print(f"Tarefas exibidas para o investigador: {[task.task_id for task in tasks]}")
    assert tasks == [own_task]
