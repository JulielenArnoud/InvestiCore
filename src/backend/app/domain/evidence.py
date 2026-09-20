from datetime import date

class Evidence:  # Evidencia
    def __init__(self, evidence_id: int, type: str, description: str, collection_date: date, collection_location: str):
        self.evidence_id = evidence_id                  # idEvidencia
        self.type = type                                # tipo
        self.description = description                  # descricao
        self.collection_date = collection_date          # dataColeta
        self.collection_location = collection_location  # localColeta