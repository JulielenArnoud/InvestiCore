from abc import ABC, abstractmethod
from typing import Optional

from app.domain.dossier import Dossier
from app.domain.investigated_entity import InvestigatedEntity


class DossierRepository(ABC):
    """Porta de persistência de Dossiês e do vínculo Dossiê <-> Entidade (RF03 / UC03)."""

    @abstractmethod
    def add(self, dossier: Dossier) -> Dossier:
        """Cria o dossiê e devolve-o com o id atribuído."""

    @abstractmethod
    def get(self, dossier_id: int) -> Optional[Dossier]: ...

    @abstractmethod
    def list_all(self) -> list[Dossier]: ...

    @abstractmethod
    def update(self, dossier: Dossier) -> Dossier:
        """Raises: DossierNotFoundError."""

    @abstractmethod
    def link_entity(self, dossier_id: int, entity_id: int) -> None:
        """Vincula a entidade ao dossiê. Idempotente.

        Raises: DossierNotFoundError, EntityNotFoundError.
        """

    @abstractmethod
    def unlink_entity(self, dossier_id: int, entity_id: int) -> None:
        """Remove apenas o vínculo; a entidade e seu histórico permanecem (UC22)."""

    @abstractmethod
    def list_entities(self, dossier_id: int) -> list[InvestigatedEntity]:
        """Raises: DossierNotFoundError."""
