from app.domain.user import User

class ForensicExpert(User):  # Perito
    def __init__(self, user_id: int, name: str, email: str, password: str, phone: int, access_level: str,
                 specialty: str, professional_license: str):
        # Chama o construtor da classe pai (User)
        super().__init__(user_id, name, email, password, phone, access_level)
        self.specialty = specialty                      # especialidade
        self.professional_license = professional_license # registroProfissional