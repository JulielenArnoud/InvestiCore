class User:  # Usuario
    def __init__(self, user_id: int, name: str, email: str, password: str, phone: int, access_level: str):
        self.user_id = user_id          # idUsuario
        self.name = name                # nome
        self.email = email              # email
        self.password = password        # senha
        self.phone = phone              # telefone
        self.access_level = access_level # nivelAcesso