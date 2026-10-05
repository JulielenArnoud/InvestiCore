from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from app.core.crypto import decrypt_text, encrypt_text


class EncryptedText(TypeDecorator):
    """Coluna de texto criptografada em repouso (Fernet).

    O código continua lendo e gravando texto puro; o banco só guarda o texto
    cifrado. Atenção: a cifra é não determinística, então não dá para filtrar
    (WHERE), ordenar nem criar índice único sobre uma coluna EncryptedText.
    Campos usados em busca (ex.: e-mail no login) ficam fora dela.
    """

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else encrypt_text(value)

    def process_result_value(self, value, dialect):
        return None if value is None else decrypt_text(value)
