"""State pattern applied to the investigation request status.

Each status is an object that knows whether the request can still be decided
by the manager (accepted or rejected).
"""

from __future__ import annotations


class RequestState:
    """Base state. Concrete states only override what changes."""

    name: str = ""
    can_be_decided: bool = True


class Pending(RequestState):
    name = "pending"


class UnderReview(RequestState):
    name = "under_review"


class Accepted(RequestState):
    name = "accepted"
    can_be_decided = False


class Rejected(RequestState):
    name = "rejected"
    can_be_decided = False


_STATES: dict[str, RequestState] = {}
for _state in (Pending(), UnderReview(), Accepted(), Rejected()):
    _STATES[_state.name] = _state


def request_state_of(status: object) -> RequestState:
    """Return the state object for a request status (plain text or enum)."""
    text = str(getattr(status, "value", status))
    try:
        return _STATES[text]
    except KeyError:
        raise ValueError(f"Status de solicitação desconhecido: '{text}'.") from None