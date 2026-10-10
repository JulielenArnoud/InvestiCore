from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.exceptions import DuplicateEntityError, EntityNotFoundError
from app.application.ports.investigated_entity_repository import (
    InvestigatedEntityRepository,
)
from app.core.crypto import blind_index
from app.domain.investigated_entity import InvestigatedEntity
from app.infrastructure.database.models.investigated_entity_model import (
    InvestigatedEntityModel,
    normalize_document,
)


class SqlAlchemyInvestigatedEntityRepository(InvestigatedEntityRepository):
    """SQLAlchemy adapter for persisting investigated entities."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def _find_model_by_document(
        self,
        document: str,
    ) -> Optional[InvestigatedEntityModel]:
        # O documento é cifrado de forma não determinística (EncryptedText), então a
        # busca usa o índice cego (HMAC) do documento normalizado.
        key = blind_index(normalize_document(document))
        return self._session.scalars(
            select(InvestigatedEntityModel).where(
                InvestigatedEntityModel.document_key == key
            )
        ).first()

    def save(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        if entity.id is None:
            return self.add(entity)
        return self.update(entity)

    def find_by_id(self, entity_id: int) -> InvestigatedEntity | None:
        return self.get(entity_id)

    def add(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        if not entity.document:
            raise ValueError(
                "O documento é obrigatório para persistir a entidade no banco."
            )

        existing = self._find_model_by_document(entity.document)
        if existing is not None:
            raise DuplicateEntityError(entity.document, existing.id)

        model = InvestigatedEntityModel(
            id=entity.id,
            name=entity.name,
            type=entity.type,
            document=entity.document,
            document_key=blind_index(normalize_document(entity.document)),
            address=entity.address,
        )

        # Savepoint: se outra transação gravar o mesmo documento entre a checagem
        # acima e o flush, o IntegrityError desfaz só este trecho e é convertido em
        # DuplicateEntityError, sem invalidar a transação de quem chamou.
        try:
            with self._session.begin_nested():
                self._session.add(model)
                self._session.flush()
        except IntegrityError:
            existing = self._find_model_by_document(entity.document)
            if existing is not None:
                raise DuplicateEntityError(entity.document, existing.id)
            raise

        return model.to_domain()

    def get(self, entity_id: int) -> Optional[InvestigatedEntity]:
        model = self._session.get(InvestigatedEntityModel, entity_id)
        return model.to_domain() if model is not None else None

    def find_by_document(
        self,
        document: str,
    ) -> Optional[InvestigatedEntity]:
        if not document or not document.strip():
            return None

        model = self._find_model_by_document(document)
        return model.to_domain() if model is not None else None

    def list_all(self) -> list[InvestigatedEntity]:
        models = self._session.scalars(
            select(InvestigatedEntityModel).order_by(InvestigatedEntityModel.id)
        )
        return [model.to_domain() for model in models]

    def update(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        if entity.id is None:
            # -1 indica uma entidade ainda sem ID (nunca persistida).
            raise EntityNotFoundError(-1)

        if not entity.document:
            raise ValueError(
                "O documento é obrigatório para persistir a entidade no banco."
            )

        model = self._session.get(InvestigatedEntityModel, entity.id)
        if model is None:
            raise EntityNotFoundError(entity.id)

        other = self._find_model_by_document(entity.document)
        if other is not None and other.id != model.id:
            raise DuplicateEntityError(entity.document, other.id)

        model.name = entity.name
        model.type = entity.type
        model.document = entity.document
        model.document_key = blind_index(normalize_document(entity.document))
        model.address = entity.address

        self._session.flush()
        return model.to_domain()