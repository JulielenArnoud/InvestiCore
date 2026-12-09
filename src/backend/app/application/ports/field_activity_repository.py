"""Port (interface) of the field activity repository."""

from __future__ import annotations

from datetime import date, time
from typing import Any, Protocol

from app.domain.field_activity import FieldActivity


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

    # Salva a entidade de domínio já validada e devolve a mesma entidade, com o ID gerado.
    # O modelo do banco fica com o adaptador, por isso a porta não o conhece.
    def save_activity(self, activity: FieldActivity) -> FieldActivity:
        """Persists the field activity and returns it with the generated ID."""
        ...
