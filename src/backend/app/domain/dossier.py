from datetime import date

class Dossier:  # Dossie
    def __init__(self, dossier_id: int, registration_number: float, creation_date: date, observations: str):
        self.dossier_id = dossier_id                    # idDossie
        self.registration_number = registration_number  # numeroRegistro
        self.creation_date = creation_date              # dataCriacao
        self.observations = observations                # observacoes