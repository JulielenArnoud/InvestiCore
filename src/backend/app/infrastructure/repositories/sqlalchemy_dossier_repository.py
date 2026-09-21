from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.exceptions import DossierNotFoundError, EntityNotFoundError
from app.application.ports.dossier_repository import DossierRepository
from app.domain.dossier import Dossier
from app.domain.investigated_entity import InvestigatedEntity
from app.infrastructure.models import DossierModel, InvestigatedEntityModel


class SqlAlchemyDossierRepository(DossierRepository):
    """As operações fazem flush; o commit fica com quem controla a sessão."""

    def __init__(self, session: Session):
        self._session = session

    def _get_model(self, dossier_id: int) -> DossierModel:
        model = self._session.get(DossierModel, dossier_id)
        if model is None:
            raise DossierNotFoundError(dossier_id)
        return model

    def add(self, dossier: Dossier) -> Dossier:
        model = DossierModel(
            id=dossier.dossier_id,
            registration_number=dossier.registration_number,
            creation_date=dossier.creation_date,
            observations=dossier.observations,
        )
        self._session.add(model)
        self._session.flush()
        return model.to_domain()

    def get(self, dossier_id: int) -> Optional[Dossier]:
        model = self._session.get(DossierModel, dossier_id)
        return model.to_domain() if model else None

    def list_all(self) -> list[Dossier]:
        models = self._session.scalars(select(DossierModel).order_by(DossierModel.id))
        return [m.to_domain() for m in models]

    def update(self, dossier: Dossier) -> Dossier:
        model = self._get_model(dossier.dossier_id)
        model.registration_number = dossier.registration_number
        model.creation_date = dossier.creation_date
        model.observations = dossier.observations
        self._session.flush()
        return model.to_domain()

    def link_entity(self, dossier_id: int, entity_id: int) -> None:
        dossier = self._get_model(dossier_id)
        entity = self._session.get(InvestigatedEntityModel, entity_id)
        if entity is None:
            raise EntityNotFoundError(entity_id)
        if entity not in dossier.entities:
            dossier.entities.append(entity)
            self._session.flush()

    def unlink_entity(self, dossier_id: int, entity_id: int) -> None:
        dossier = self._get_model(dossier_id)
        entity = self._session.get(InvestigatedEntityModel, entity_id)
        if entity is not None and entity in dossier.entities:
            dossier.entities.remove(entity)  # remove só a linha da tabela de associação
            self._session.flush()

    def list_entities(self, dossier_id: int) -> list[InvestigatedEntity]:
        return [e.to_domain() for e in self._get_model(dossier_id).entities]
