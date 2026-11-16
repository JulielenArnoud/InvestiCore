"""Port (interface) of the field activity repository."""

from __future__ import annotations

from datetime import date, time
from typing import Any, Protocol


class FieldActivityRepository(Protocol):
    """Contract that the field activity use case needs from the repository."""

    def get_task_by_id(self, task_id: int) -> Any | None:
        """Returns the task with the given ID, or None."""
        ...

    def check_time_conflict(
        self,
        investigator_id: int,
        activity_date: date,
        start_time: time,
        end_time: time,
    ) -> bool:
        """Tells whether the investigator already has an activity in that period."""
        ...

    def save_activity(self, activity_model: Any) -> Any:
        """Persists the field activity and returns it."""
        ...
