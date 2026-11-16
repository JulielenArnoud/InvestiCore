from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.ports.investigation_request_repository import (
    InvestigationRequestRepository,
)
from app.domain.investigation_request import InvestigationRequest, RequestStatus
from app.infrastructure.database.models.investigation_request_model import (
    InvestigationRequestModel,
)


def _as_utc(value: datetime) -> datetime:
    # O SQLite não guarda fuso horário: datas lidas sem tzinfo são tratadas como UTC.
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _to_domain(model: InvestigationRequestModel) -> InvestigationRequest:
    return InvestigationRequest(
        case_description=model.case_description,
        client_name=model.client_name,
        id=UUID(model.id),
        created_at=_as_utc(model.created_at),
        status=RequestStatus(model.status),
        consent_given=model.consent_given,
        consent_at=_as_utc(model.consent_at),
        decided_at=_as_utc(model.decided_at) if model.decided_at else None,
        rejection_reason=model.rejection_reason,
    )


class SqlAlchemyInvestigationRequestRepository(InvestigationRequestRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, request: InvestigationRequest) -> None:
        model = self._session.get(InvestigationRequestModel, str(request.id))
        if model is None:
            model = InvestigationRequestModel(id=str(request.id))
            self._session.add(model)

        model.case_description = request.case_description
        model.client_name = request.client_name
        model.status = request.status.value
        model.consent_given = request.consent_given
        model.consent_at = request.consent_at
        model.created_at = request.created_at
        model.decided_at = request.decided_at
        model.rejection_reason = request.rejection_reason
        self._session.commit()

    def find_by_id(self, request_id: UUID) -> InvestigationRequest | None:
        model = self._session.get(InvestigationRequestModel, str(request_id))
        return _to_domain(model) if model is not None else None

    def list_all(self) -> list[InvestigationRequest]:
        models = self._session.scalars(
            select(InvestigationRequestModel).order_by(InvestigationRequestModel.created_at)
        )
        return [_to_domain(model) for model in models]