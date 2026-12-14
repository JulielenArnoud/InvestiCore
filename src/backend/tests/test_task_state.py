from enum import Enum

import pytest

from app.domain.task_state import state_of, validate_transition


@pytest.mark.parametrize("status", ["Concluída", "Cancelada", "completed", "cancelled"])
def test_final_states_do_not_accept_activities(status):
    assert state_of(status).accepts_activities is False


@pytest.mark.parametrize(
    "status", ["Não Atribuída", "Pendente", "Em andamento", "pending", "in_progress"]
)
def test_active_states_accept_activities(status):
    assert state_of(status).accepts_activities is True


def test_accepts_enum_with_text_value():
    class Status(str, Enum):
        DONE = "completed"

    assert state_of(Status.DONE).name == "Concluída"


def test_unknown_status_raises():
    with pytest.raises(ValueError, match="desconhecido"):
        state_of("Arquivada")


def test_valid_transition():
    validate_transition("Pendente", "Em andamento")
    validate_transition("Em andamento", "Concluída")


@pytest.mark.parametrize(
    "current,new",
    [("Concluída", "Pendente"), ("Cancelada", "Em andamento"), ("Pendente", "Concluída")],
)
def test_invalid_transition(current, new):
    with pytest.raises(ValueError, match="Não é possível mudar"):
        validate_transition(current, new)