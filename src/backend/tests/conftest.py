import os

from cryptography.fernet import Fernet

# Chave só para os testes: definida antes de qualquer import de `app`.
os.environ.setdefault("FIELD_ENCRYPTION_KEY", Fernet.generate_key().decode())
