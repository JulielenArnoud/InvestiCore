from enum import Enum


class InvestigatedEntityType(str, Enum):
    PERSON = "person"
    ORGANIZATION = "organization"
    VEHICLE = "vehicle"
    OTHER = "other"


class InvestigatedEntity:
    """Investigated Entity domain entity."""

    def __init__(
        self,
        entity_id: int | None = None,
        name: str = "",
        type: str | InvestigatedEntityType | None = None,
        document: str | None = None,
        address: str | None = None,
        *,
        id: int | None = None,
        entity_type: InvestigatedEntityType | str | None = None,
    ) -> None:
        # Os nomeados `id` e `entity_type` têm prioridade sobre os posicionais
        # legados `entity_id` e `type`.
        self.id = id if id is not None else entity_id
        self.name = name
        self.entity_type = self._parse_type(entity_type if entity_type is not None else type)
        self.document = document
        self.address = address
        self._validate()

    @staticmethod
    def _parse_type(
        value: InvestigatedEntityType | str | None,
    ) -> InvestigatedEntityType:
        if value is None:
            raise ValueError("O tipo da entidade investigada é obrigatório.")
        if isinstance(value, InvestigatedEntityType):
            return value
        try:
            return InvestigatedEntityType(value)
        except ValueError as error:
            raise ValueError("Tipo de entidade investigada inválido.") from error

    def _validate(self) -> None:
        self.name = (self.name or "").strip()
        if not self.name:
            raise ValueError("O nome da entidade é obrigatório.")

        self.document = (self.document or "").strip() or None
        self.address = (self.address or "").strip() or None

    @property
    def entity_id(self) -> int | None:
        """Alias for compatibility with the legacy model."""
        return self.id

    @entity_id.setter
    def entity_id(self, value: int | None) -> None:
        self.id = value

    @property
    def type(self) -> str:
        """Legacy alias; the domain uses entity_type."""
        return self.entity_type.value

    @type.setter
    def type(self, value: str | InvestigatedEntityType) -> None:
        self.entity_type = self._parse_type(value)

    def update_details(
        self,
        name: str,
        document: str | None,
        address: str | None,
    ) -> None:
        self.name = name
        self.document = document
        self.address = address
        self._validate()