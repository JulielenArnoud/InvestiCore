from datetime import date

class Case:  # Caso
    def __init__(self, case_id: int, title: str, description: str, status: str, 
                 opening_date: date, closing_date: date, priority: str, secrecy_level: str):
        self.case_id = case_id                  # idCaso
        self.title = title                      # titulo
        self.description = description          # descricao
        self.status = status                    # status
        self.opening_date = opening_date        # dataAbertura
        self.closing_date = closing_date        # dataFechamento
        self.priority = priority                # prioridade
        self.secrecy_level = secrecy_level      # nivelSigilo

