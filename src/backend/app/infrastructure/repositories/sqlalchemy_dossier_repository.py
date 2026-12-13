"""SQLAlchemy implementation of the Dossier repository.

Ao gravar um dossiê novo, abre também o caso correspondente na tabela
``cases``. É esse caso que as telas de tarefas, despesas e faturas usam, então
o fluxo completo (solicitação -> dossiê -> tarefa -> despesa -> fatura) não
depende de casos criados à mão no banco.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.dossier import Dossier
from app.domain.roles import Role
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.dossier_model import DossierModel
from app.infrastructure.database.models.investigation_request_model import (
    InvestigationRequestModel,
)
from app.infrastructure.database.models.user_model import UserModel

_CASE_TITLE_LENGTH = 150
_CASE_DESCRIPTION_LENGTH = 500


def _as_utc(value: datetime) -> datetime:
    # O SQLite não guarda fuso horário: datas lidas sem tzinfo são tratadas como UTC.
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)


def _to_domain(model: DossierModel) -> Dossier:
    return Dossier(
        investigation_request_id=UUID(model.investigation_request_id),
        id=UUID(model.id),
        registration_number=model.registration_number,
        created_at=_as_utc(model.created_at),
        observations=model.observations or "",
        linked_entity_ids=[int(i) for i in (model.linked_entity_ids or "").split(",") if i],
        case_id=model.case_id,
    )


class SqlAlchemyDossierRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, dossier: Dossier) -> None:
        model = self._session.get(DossierModel, str(dossier.id))
        if model is None:
            model = DossierModel(
                id=str(dossier.id),
                investigation_request_id=str(dossier.investigation_request_id),
                registration_number=dossier.registration_number,
                created_at=dossier.created_at,
                case_id=dossier.case_id or self._open_case(dossier),
            )
            self._session.add(model)

        model.observations = dossier.observations
        model.linked_entity_ids = ",".join(str(i) for i in dossier.linked_entity_ids)
        self._session.commit()
        dossier.case_id = model.case_id

    def find_by_id(self, dossier_id: UUID) -> Dossier | None:
        model = self._session.get(DossierModel, str(dossier_id))
        return _to_domain(model) if model is not None else None

    def list_all(self) -> list[Dossier]:
        models = self._session.scalars(select(DossierModel).order_by(DossierModel.created_at))
        return [_to_domain(model) for model in models]

    def _open_case(self, dossier: Dossier) -> int:
        request = self._session.get(
            InvestigationRequestModel, str(dossier.investigation_request_id)
        )
        description = request.case_description if request else dossier.observations
        title = f"Dossiê {dossier.registration_number}"
        if request and request.client_name:
            title = f"{title} - {request.client_name}"

        case = CaseModel(
            title=title[:_CASE_TITLE_LENGTH],
            description=(description or "")[:_CASE_DESCRIPTION_LENGTH] or None,
            status="ABERTO",
            opening_date=dossier.created_at.date(),
            client_id=self._resolve_client_id(request.client_name if request else None),
        )
        self._session.add(case)
        self._session.flush()
        return case.id

    def _resolve_client_id(self, client_name: str | None) -> int:
        """Encontra o usuário cliente dono da solicitação.

        A solicitação é pública e guarda só o nome informado pelo cliente; ele é
        comparado com o nome e o e-mail dos usuários com perfil de cliente (o
        nome é criptografado no banco, por isso a comparação é feita aqui). Sem
        correspondência, usa o primeiro cliente cadastrado.
        """
        clients = list(
            self._session.scalars(
                select(UserModel).where(UserModel.role == Role.CLIENT).order_by(UserModel.id)
            )
        )
        if not clients:
            return 0
        wanted = (client_name or "").strip().lower()
        for client in clients:
            if wanted and wanted in {(client.name or "").lower(), client.email.lower()}:
                return client.id
        return clients[0].id
