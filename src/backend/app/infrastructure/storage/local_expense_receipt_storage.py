"""Encrypted local adapter for expense receipt files."""

import hashlib
import ntpath
import os
import re
from base64 import urlsafe_b64decode
from pathlib import Path
from uuid import uuid4

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.application.ports.expense_receipt_storage import ExpenseReceiptStorage
from app.domain.evidence import MAX_FILE_SIZE_BYTES
from app.domain.expense import ExpenseReceipt

_MAGIC = b"ICR1"
_AAD = b"investicore-expense-receipt-v1"
_KEY_PATTERN = re.compile(r"^[0-9a-f]{32}\.blob$")
_ALLOWED_TYPES = {
    "application/pdf": lambda data: data.startswith(b"%PDF-"),
    "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
}


class LocalExpenseReceiptStorage(ExpenseReceiptStorage):
    def __init__(self, base_directory: str | Path, encryption_key: str | bytes):
        self.base_directory = Path(base_directory).resolve()
        self.base_directory.mkdir(parents=True, exist_ok=True)
        configured_keys = (
            encryption_key.decode("ascii")
            if isinstance(encryption_key, bytes)
            else encryption_key
        )
        try:
            self._keys = [
                urlsafe_b64decode(key.strip().encode("ascii"))
                for key in configured_keys.split(",")
                if key.strip()
            ]
        except (ValueError, UnicodeEncodeError) as error:
            raise ValueError("Chave de criptografia de comprovantes inválida.") from error
        if not self._keys or any(len(key) != 32 for key in self._keys):
            raise ValueError("Comprovantes exigem uma chave AES-256 válida.")

    def save(self, filename: str, content_type: str, content: bytes) -> ExpenseReceipt:
        display_name = ntpath.basename((filename or "").replace("/", "\\")).strip()
        display_name = re.sub(r'[\x00-\x1f\x7f"/:\\]+', "_", display_name)[:255]
        if not display_name:
            raise ValueError("O nome do comprovante é obrigatório.")
        signature_check = _ALLOWED_TYPES.get(content_type)
        if signature_check is None:
            raise ValueError("Formato de comprovante não suportado.")
        if not content:
            raise ValueError("O comprovante enviado está vazio.")
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise ValueError("O comprovante excede o limite de 25 MB.")
        if not signature_check(content):
            raise ValueError("O conteúdo não corresponde ao formato informado.")

        storage_key = f"{uuid4().hex}.blob"
        nonce = os.urandom(12)
        ciphertext = AESGCM(self._keys[0]).encrypt(nonce, content, _AAD)
        self._path_for(storage_key).write_bytes(_MAGIC + nonce + ciphertext)
        return ExpenseReceipt(
            storage_key=storage_key,
            filename=display_name,
            content_type=content_type,
            size_bytes=len(content),
            checksum=f"sha256:{hashlib.sha256(content).hexdigest()}",
        )

    def read(self, storage_key: str) -> bytes:
        blob = self._path_for(storage_key).read_bytes()
        if len(blob) < len(_MAGIC) + 12 + 16 or not blob.startswith(_MAGIC):
            raise ValueError("O comprovante armazenado está inválido.")
        nonce = blob[len(_MAGIC) : len(_MAGIC) + 12]
        ciphertext = blob[len(_MAGIC) + 12 :]
        for key in self._keys:
            try:
                return AESGCM(key).decrypt(nonce, ciphertext, _AAD)
            except InvalidTag:
                continue
        raise ValueError("Falha na integridade do comprovante armazenado.")

    def delete(self, storage_key: str) -> None:
        self._path_for(storage_key).unlink(missing_ok=True)

    def _path_for(self, storage_key: str) -> Path:
        if not _KEY_PATTERN.fullmatch(storage_key or ""):
            raise ValueError("Identificador de armazenamento inválido.")
        target = (self.base_directory / storage_key).resolve()
        if target.parent != self.base_directory:
            raise ValueError("Caminho de armazenamento inválido.")
        return target
