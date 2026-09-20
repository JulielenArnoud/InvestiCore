from app.domain.user import User

class HeadOfInvestigation(User):  # ChefeDeInvestigacao
    def __init__(self, user_id: int, name: str, email: str, password: str, phone: int, access_level: str,
                 department: str, secrecy_level: str):
        # Chama o construtor da classe pai (User)
        super().__init__(user_id, name, email, password, phone, access_level)
        self.department = department            # departamento
        self.secrecy_level = secrecy_level      # nivelSigilo