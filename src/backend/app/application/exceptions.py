class DossierNotFoundError(Exception):
    def __init__(self, dossier_id: int):
        super().__init__(f"Dossiê {dossier_id} não encontrado.")
        self.dossier_id = dossier_id


class EntityNotFoundError(Exception):
    def __init__(self, entity_id: int):
        super().__init__(f"Entidade investigada {entity_id} não encontrada.")
        self.entity_id = entity_id


class DuplicateEntityError(Exception):
    """Já existe uma entidade com o mesmo documento (UC22 - Cenário de Erro I).

    Carrega o id da entidade existente para que a camada de aplicação possa
    oferecer ao analista a opção de vincular o registro já cadastrado.
    """

    def __init__(self, document: str, existing_entity_id: int):
        super().__init__(
            f"Já existe a entidade {existing_entity_id} com o documento '{document}'."
        )
        self.document = document
        self.existing_entity_id = existing_entity_id
