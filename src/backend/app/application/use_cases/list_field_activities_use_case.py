class ListFieldActivitiesUseCase:
    """
    UC10 – List field activities / Issue #24
    Lists the field activities of a task or of the authenticated investigator.
    """

    def __init__(self, task_repository):
        self.task_repository = task_repository

    def by_task(self, task_id: int, investigator_id: int):
        """
        Returns the activity history of a task:
        1. Checks whether the task exists.
        2. Checks whether the task is assigned to the investigator.
        3. Returns the activities of the task.
        """
        task = self.task_repository.get_task_by_id(task_id)
        if task is None:
            raise ValueError("Tarefa não encontrada.")

        if task.assigned_investigator_id != investigator_id:
            raise PermissionError(
                "O investigador não tem permissão para consultar as atividades desta tarefa."
            )

        return self.task_repository.get_activities_by_task(task_id)

    def by_investigator(self, investigator_id: int):
        """
        Returns all field activities recorded by the investigator.
        """
        return self.task_repository.get_activities_by_investigator(investigator_id)
