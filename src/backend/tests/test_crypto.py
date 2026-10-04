import pytest
from cryptography.fernet import Fernet

from app.core import crypto
from app.core.config import settings


def test_encrypt_then_decrypt_returns_original_text():
    token = crypto.encrypt_text("Maria Silva")
    assert crypto.decrypt_text(token) == "Maria Silva"


def test_ciphertext_does_not_contain_plain_text():
    token = crypto.encrypt_text("Maria Silva")
    assert "Maria" not in token
    assert token != "Maria Silva"


def test_same_text_produces_different_ciphertexts():
    assert crypto.encrypt_text("igual") != crypto.encrypt_text("igual")


def test_wrong_key_cannot_decrypt(monkeypatch):
    token = crypto.encrypt_text("segredo")
    monkeypatch.setattr(settings, "FIELD_ENCRYPTION_KEY", Fernet.generate_key().decode())
    with pytest.raises(ValueError):
        crypto.decrypt_text(token)


def test_plain_text_in_database_is_rejected_when_reading():
    with pytest.raises(ValueError):
        crypto.decrypt_text("texto gravado sem criptografia")


def test_missing_key_fails_with_clear_message(monkeypatch):
    monkeypatch.setattr(settings, "FIELD_ENCRYPTION_KEY", "")
    with pytest.raises(crypto.EncryptionKeyError, match="FIELD_ENCRYPTION_KEY"):
        crypto.ensure_encryption_configured()


def test_invalid_key_fails_with_clear_message(monkeypatch):
    monkeypatch.setattr(settings, "FIELD_ENCRYPTION_KEY", "isto-nao-e-uma-chave")
    with pytest.raises(crypto.EncryptionKeyError, match="inválida"):
        crypto.encrypt_text("x")


def test_key_rotation_new_key_encrypts_and_old_key_still_decrypts(monkeypatch):
    old_key = settings.FIELD_ENCRYPTION_KEY
    token_with_old_key = crypto.encrypt_text("dado antigo")

    new_key = Fernet.generate_key().decode()
    monkeypatch.setattr(settings, "FIELD_ENCRYPTION_KEY", f"{new_key},{old_key}")

    assert crypto.decrypt_text(token_with_old_key) == "dado antigo"
    token_with_new_key = crypto.encrypt_text("dado novo")

    monkeypatch.setattr(settings, "FIELD_ENCRYPTION_KEY", new_key)
    assert crypto.decrypt_text(token_with_new_key) == "dado novo"
