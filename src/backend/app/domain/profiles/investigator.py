from app.domain.user import User

class Investigator(User):  # Investigador
    def __init__(self, user_id: int, name: str, email: str, password: str, phone: int, access_level: str,
                 registration_id: int, area_of_expertise: str):
        # Chama o construtor da classe pai (User)
        super().__init__(user_id, name, email, password, phone, access_level)
        self.registration_id = registration_id      # matricula
        self.area_of_expertise = area_of_expertise  # areaAtuacao