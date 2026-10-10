"""Symmetric encryption (Fernet: AES-128-CBC + HMAC-SHA256) of fields at rest."""

import hashlib
import hmac
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken, MultiFernet

from app.core.config import settings

GENERATE_KEY_HINT = (
    'python -c "from cryptography.fernet import Fernet; '
    'print(Fernet.generate_key().decode())"'
)


class EncryptionKeyError(RuntimeError):
    """The encryption key is missing or invalid."""


@lru_cache(maxsize=8)
def _build_cipher(raw_keys: str) -> MultiFernet:
    keys = [key.strip() for key in raw_keys.split(",") if key.strip()]
    if not keys:
        raise EncryptionKeyError(
            "FIELD_ENCRYPTION_KEY não configurada. Gere uma chave com:\n"
            f"  {GENERATE_KEY_HINT}\n"
            "e coloque no arquivo .env (veja .env.example)."
        )
    try:
        return MultiFernet([Fernet(key) for key in keys])
    except (ValueError, TypeError) as exc:
        raise EncryptionKeyError(
            "FIELD_ENCRYPTION_KEY inválida: use chaves geradas por Fernet.generate_key()."
        ) from exc


def ensure_encryption_configured() -> None:
    """Fails early (at startup) if the key is not configured."""
    _build_cipher(settings.FIELD_ENCRYPTION_KEY)


def blind_index(value: str) -> str:
    # Chamado só para validar a chave (levanta EncryptionKeyError se ausente ou inválida).
    _build_cipher(settings.FIELD_ENCRYPTION_KEY)
    # O índice cego (HMAC) usa apenas a primeira chave da lista: se ela mudar numa
    # rotação, os índices já gravados (ex.: document_key) deixam de ser encontrados.
    key = settings.FIELD_ENCRYPTION_KEY.split(",")[0].strip().encode("ascii")
    return hmac.new(key, value.encode("utf-8"), hashlib.sha256).hexdigest()


def encrypt_text(plain_text: str) -> str:
    cipher = _build_cipher(settings.FIELD_ENCRYPTION_KEY)
    return cipher.encrypt(plain_text.encode("utf-8")).decode("ascii")


def decrypt_text(token: str) -> str:
    cipher = _build_cipher(settings.FIELD_ENCRYPTION_KEY)
    try:
        return cipher.decrypt(token.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError(
            "Não foi possível descriptografar o campo: chave incorreta ou valor "
            "gravado sem criptografia."
        ) from exc
