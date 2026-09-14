from datetime import date

class Task:  # Tarefa
    def __init__(self, task_id: int, description: str, status: str, deadline: date, priority: str):
        self.task_id = task_id          # idTarefa
        self.description = description  # descricao
        self.status = status            # status
        self.deadline = deadline        # dataLimite
        self.priority = priority        # prioridade