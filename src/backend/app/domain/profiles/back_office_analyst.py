from app.domain.user import User

class BackOfficeAnalyst(User):  # Analista
    def __init__(self, user_id: int, name: str, email: str, password: str, phone: int, access_level: str,
                 sector: str, responsibility_level: str):
        # Chama o construtor da classe pai (User)
        super().__init__(user_id, name, email, password, phone, access_level)
        self.sector = sector                            # setor
        self.responsibility_level = responsibility_level # nivelResponsabilidade