from datetime import date

#TODO Classe não presente explicitamente no diagrama, mas solicitada no prompt anterior
class FieldActivity:  # AtividadeDeCampo
    def __init__(self, activity_id: int, description: str, execution_date: date, location: str, observations: str = ""):
        self.activity_id = activity_id      # idAtividade
        self.description = description      # descricao
        self.execution_date = execution_date # dataRealizacao
        self.location = location            # local
        self.observations = observations    # observacoes