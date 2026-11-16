"""Port (interface) of the field activity repository."""

from __future__ import annotations

from datetime import date, time
from typing import Any, Protocol


# Contrato que o caso de uso de atividades de campo usa para acessar os dados.
# Quem implementa não precisa herdar desta classe: basta ter os mesmos métodos.
class FieldActivityRepository(Protocol):
    """Contract that the field activity use case needs from the repository."""

    # Busca a tarefa para checar se ela existe e se está atribuída ao investigador.
    def get_task_by_id(self, task_id: int) -> Any | None:
        """Returns the task with the given ID, or None."""
        ...

    # Pergunta se o investigador já tem atividade no mesmo período. A regra de
    # conflito continua no caso de uso; aqui só se pede a resposta.
    def check_time_conflict(
        self,
        investigator_id: int,
        activity_date: date,
        start_time: time,
        end_time: time,
    ) -> bool:
        """Tells whether the investigator already has an activity in that period."""
        ...

    # Salva a atividade já montada pelo caso de uso e devolve o que foi salvo.
    def save_activity(self, activity_model: Any) -> Any:
        """Persists the field activity and returns it."""
        ...