class InvestigatedEntity:  # EntidadeInvestigada
    def __init__(self, entity_id: int, name: str, type: str, document: str, address: str):
        self.entity_id = entity_id  # idEntidade
        self.name = name            # nome
        self.type = type            # tipo
        self.document = document    # documento
        self.address = address      # endereco