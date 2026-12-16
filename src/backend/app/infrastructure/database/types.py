from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from app.core.crypto import decrypt_text, encrypt_text


class EncryptedText(TypeDecorator):
    """Text column encrypted at rest (Fernet).

    The code keeps reading and writing plain text; the database only stores the
    ciphertext. Warning: the encryption is non-deterministic, so it is not possible to filter
    (WHERE), sort or create a unique index on an EncryptedText column.
    Fields used in searches (e.g., the e-mail at login) are kept out of it.
    """

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else encrypt_text(value)

    def process_result_value(self, value, dialect):
        return None if value is None else decrypt_text(value)
