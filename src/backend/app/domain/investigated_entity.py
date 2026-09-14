"""Entidade de domínio Entidade Investigada (RF22 / UC22).

Representa pessoas, organizações, veículos ou outros elementos
relevantes vinculados a um dossiê de investigação.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import UUID, uuid4

MAX_NAME_LENGTH = 200
MAX_DOCUMENT_LENGTH = 50
MAX_ADDRESS_LENGTH = 300


class InvestigatedEntityType(str, Enum):
    """Tipos de entidade previstos no UC22."""

    PERSON = "person"
    ORGANIZATION = "organization"
    VEHICLE = "vehicle"
    OTHER = "other"


@dataclass
class InvestigatedEntity:
    """Uma entidade (pessoa, organização, veículo etc.) investigada.

    document é usado para checar possíveis duplicidades antes do
    cadastro, conforme o Cenário de Erro I do UC22. Nem toda entidade
    tem documento (ex: um veículo pode ser identificado só pela
    placa, guardada aqui também como document).
    """

    name: str
    entity_type: InvestigatedEntityType
    id: UUID = field(default_factory=uuid4)
    document: str | None = None
    address: str | None = None

    def __post_init__(self) -> None:
        name = (self.name or "").strip()
        if not name:
            raise ValueError("O nome da entidade é obrigatório.")
        if len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"O nome deve ter no máximo {MAX_NAME_LENGTH} caracteres.")

        document = (self.document or "").strip() or None
        if document is not None and len(document) > MAX_DOCUMENT_LENGTH:
            raise ValueError(f"O documento deve ter no máximo {MAX_DOCUMENT_LENGTH} caracteres.")

        address = (self.address or "").strip() or None
        if address is not None and len(address) > MAX_ADDRESS_LENGTH:
            raise ValueError(f"O endereço deve ter no máximo {MAX_ADDRESS_LENGTH} caracteres.")

        self.name = name
        self.document = document
        self.address = address

    def update_details(self, name: str, document: str | None, address: str | None) -> None:
        """Atualiza os dados cadastrais, reaplicando as mesmas validações.

        Corresponde ao Cenário Alternativo II do UC22 (Editar Entidade).
        """

        self.name = name
        self.document = document
        self.address = address
        self.__post_init__()

