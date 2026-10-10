"""In-memory implementation of the Investigation Request repository.

It serves both for the tests and for running the backend before
a real database exists.
"""

from __future__ import annotations

from uuid import UUID

from app.domain.investigation_request import InvestigationRequest


class InMemoryInvestigationRequestRepository:
    """Stores the requests in an in-memory dictionary of the process."""

    def __init__(self) -> None:
        self._requests: dict[UUID, InvestigationRequest] = {}

    def save(self, request: InvestigationRequest) -> None:
        self._requests[request.id] = request

    def find_by_id(self, request_id: UUID) -> InvestigationRequest | None:
        return self._requests.get(request_id)

    def list_all(self) -> list[InvestigationRequest]:
        return list(self._requests.values())
