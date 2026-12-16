"""Port (interface) of the Investigation Request repository.

The use case depends only on this, never on a concrete database
implementation.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.investigation_request import InvestigationRequest


class InvestigationRequestRepository(Protocol):
    """Contract that any request repository must follow."""

    def save(self, request: InvestigationRequest) -> None:
        """Persists a new request."""
        ...

    def find_by_id(self, request_id: UUID) -> InvestigationRequest | None:
        """Finds a request by id, returns None if it does not exist."""
        ...

    def list_all(self) -> list[InvestigationRequest]:
        """Lists all registered requests."""
        ...
