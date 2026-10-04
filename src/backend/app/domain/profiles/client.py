class Client:  # Cliente
    def __init__(self, client_id: int, name: str, email: str, phone: int | None = None, address: str | None = None):
        self.client_id = client_id  # idCliente
        self.name = name            # nome
        self.email = email          # email
        self.phone = phone          # telefone
        self.address = address      # endereco