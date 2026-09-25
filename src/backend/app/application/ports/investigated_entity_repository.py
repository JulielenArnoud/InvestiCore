from abc import ABC, abstractmethod
from typing import Optional

from app.domain.investigated_entity import InvestigatedEntity


class InvestigatedEntityRepository(ABC):
    """Porta de persistência de Entidades Investigadas (RF22 / UC22)."""

    @abstractmethod
    def add(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        """Cadastra a entidade e devolve-a com o id atribuído.

        Raises:
            DuplicateEntityError: se já existir entidade com o mesmo documento.
        """

    @abstractmethod
    def get(self, entity_id: int) -> Optional[InvestigatedEntity]: ...

    @abstractmethod
    def find_by_document(self, document: str) -> Optional[InvestigatedEntity]:
        """Busca por documento, ignorando pontuação (CPF/CNPJ formatado ou não)."""

    @abstractmethod
    def list_all(self) -> list[InvestigatedEntity]: ...

    @abstractmethod
    def update(self, entity: InvestigatedEntity) -> InvestigatedEntity:
        """Raises:
        EntityNotFoundError: se a entidade não existir.
        DuplicateEntityError: se o novo documento pertencer a outra entidade.
        """
