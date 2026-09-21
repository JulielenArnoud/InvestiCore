from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.exceptions import DuplicateEntityError, EntityNotFoundError
from app.application.ports.investigated_entity_repository import InvestigatedEntityRepository
from app.domain.investigated_entity import InvestigatedEntity
from app.infrastructure.models import InvestigatedEntityModel, normalize_document


class SqlAlchemyInvestigatedEntityRepository(InvestigatedEntityRepository):
    """As operações fazem flush; o commit fica com quem controla a sessão
    (ver `session_scope`), permitindo criar dossiê + entidades atomicamente."""

    def __init__(self, session: Session):
        self._session = session

    def _find_model_by_document(self, document: str) -> Optional[InvestigatedEntityModel]:
        key = normalize_document(document)
        return self._session.scalars(
            select(InvestigatedEntityModel).where(InvestigatedEntityModel.document_key == key)
        ).first()

    def add(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        existing = self._find_model_by_document(entity.document)
        if existing:
            raise DuplicateEntityError(entity.document, existing.id)

        model = InvestigatedEntityModel(
            id=entity.entity_id,
            name=entity.name,
            type=entity.type,
            document=entity.document,
            document_key=normalize_document(entity.document),
            address=entity.address,
        )
        try:
            # SAVEPOINT: se a unique constraint disparar (corrida entre
            # requisições), só este INSERT é desfeito, não a sessão inteira.
            with self._session.begin_nested():
                self._session.add(model)
        except IntegrityError:
            existing = self._find_model_by_document(entity.document)
            if existing:
                raise DuplicateEntityError(entity.document, existing.id)
            raise
        return model.to_domain()

    def get(self, entity_id: int) -> Optional[InvestigatedEntity]:
        model = self._session.get(InvestigatedEntityModel, entity_id)
        return model.to_domain() if model else None

    def find_by_document(self, document: str) -> Optional[InvestigatedEntity]:
        model = self._find_model_by_document(document)
        return model.to_domain() if model else None

    def list_all(self) -> list[InvestigatedEntity]:
        models = self._session.scalars(
            select(InvestigatedEntityModel).order_by(InvestigatedEntityModel.id)
        )
        return [m.to_domain() for m in models]

    def update(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        model = self._session.get(InvestigatedEntityModel, entity.entity_id)
        if model is None:
            raise EntityNotFoundError(entity.entity_id)

        other = self._find_model_by_document(entity.document)
        if other and other.id != model.id:
            raise DuplicateEntityError(entity.document, other.id)

        model.name = entity.name
        model.type = entity.type
        model.document = entity.document
        model.document_key = normalize_document(entity.document)
        model.address = entity.address
        self._session.flush()
        return model.to_domain()
