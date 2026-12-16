"""State pattern applied to the task status.

Each status is an object that knows what a task can do while in that state.
Callers do not compare text: they ask the state.
"""

from __future__ import annotations


class TaskState:
    """Base state. Concrete states only override what changes."""

    name: str = ""
    accepts_activities: bool = True
    can_submit_for_approval: bool = False
    can_be_reviewed: bool = False
    next_states: tuple[str, ...] = ()

    def can_move_to(self, new_status: str) -> bool:
        return new_status in self.next_states


class Unassigned(TaskState):
    name = "Não Atribuída"
    next_states = ("Pendente", "Cancelada")


class Pending(TaskState):
    name = "Pendente"
    next_states = ("Em andamento", "Cancelada")


class InProgress(TaskState):
    name = "Em andamento"
    can_submit_for_approval = True
    next_states = ("Aguardando aprovação", "Concluída", "Cancelada")


class AwaitingApproval(TaskState):
    name = "Aguardando aprovação"
    can_be_reviewed = True
    next_states = ("Em andamento", "Concluída")


class Completed(TaskState):
    name = "Concluída"
    accepts_activities = False


class Cancelled(TaskState):
    name = "Cancelada"
    accepts_activities = False


_STATES: dict[str, TaskState] = {}
for _state in (
    Unassigned(),
    Pending(),
    InProgress(),
    AwaitingApproval(),
    Completed(),
    Cancelled(),
):
    _STATES[_state.name] = _state

# O enum TaskStatus usa nomes em inglês; os dois vocabulários levam ao mesmo estado
_ALIASES = {
    "unassigned": "Não Atribuída",
    "pending": "Pendente",
    "in_progress": "Em andamento",
    "awaiting_approval": "Aguardando aprovação",
    "completed": "Concluída",
    "cancelled": "Cancelada",
}


def state_of(status: object) -> TaskState:
    """Return the state object for a status (plain text or enum)."""
    text = str(getattr(status, "value", status))
    text = _ALIASES.get(text, text)
    try:
        return _STATES[text]
    except KeyError:
        raise ValueError(f"Status de tarefa desconhecido: '{text}'.") from None


def validate_transition(current: object, new: object) -> None:
    """Reject status changes that the task flow does not allow."""
    state = state_of(current)
    target = state_of(new).name
    if not state.can_move_to(target):
        raise ValueError(
            f"Não é possível mudar a tarefa de '{state.name}' para '{target}'."
        )