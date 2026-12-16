class DossierNotFoundError(Exception):
    def __init__(self, dossier_id: int):
        super().__init__(f"Dossiê {dossier_id} não encontrado.")
        self.dossier_id = dossier_id


class EntityNotFoundError(Exception):
    def __init__(self, entity_id: int):
        super().__init__(f"Entidade investigada {entity_id} não encontrada.")
        self.entity_id = entity_id


class DuplicateEntityError(Exception):
    """An entity with the same document already exists (UC22 - Error Scenario I).

    Carries the id of the existing entity so that the application layer can
    offer the analyst the option to link the already registered record.
    """

    def __init__(self, document: str, existing_entity_id: int):
        super().__init__(
            f"Já existe a entidade {existing_entity_id} com o documento '{document}'."
        )
        self.document = document
        self.existing_entity_id = existing_entity_id
