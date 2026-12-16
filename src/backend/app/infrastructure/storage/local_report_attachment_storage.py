"""Encrypted local storage adapter for immutable diligence report attachments."""

import hashlib
import ntpath
import os
import re
from base64 import urlsafe_b64decode
from pathlib import Path
from uuid import uuid4

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.application.ports.diligence_report_repository import StoredAttachment
from app.domain.evidence import MAX_FILE_SIZE_BYTES

ALLOWED_REPORT_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "audio/mpeg",
    "audio/wav",
    "audio/ogg",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
_STORAGE_KEY_PATTERN = re.compile(r"^[0-9a-f]{32}\.blob$")
_MAGIC = b"ICA1"
_AAD = b"investicore-report-attachment-v1"


class LocalReportAttachmentStorage:
    def __init__(self, base_directory: str | Path, encryption_key: str | bytes) -> None:
        self.base_directory = Path(base_directory).resolve()
        self.base_directory.mkdir(parents=True, exist_ok=True)
        configured_keys = (
            encryption_key.decode("ascii")
            if isinstance(encryption_key, bytes)
            else encryption_key
        )
        # Mesma chave dos campos em repouso; a primeira cifra e todas decifram,
        # o que mantém legíveis os anexos gravados antes de uma rotação.
        try:
            self._keys = [
                urlsafe_b64decode(key.strip().encode("ascii"))
                for key in configured_keys.split(",")
                if key.strip()
            ]
        except (ValueError, UnicodeEncodeError) as error:
            raise ValueError("Chave de criptografia de anexos inválida.") from error
        if not self._keys or any(len(key) != 32 for key in self._keys):
            raise ValueError("Anexos exigem uma chave AES-256 válida.")

    def save(
        self,
        report_id: int | None,
        filename: str,
        content_type: str,
        content: bytes,
    ) -> StoredAttachment:
        display_name = ntpath.basename((filename or "").replace("/", "\\")).strip()
        if not display_name:
            raise ValueError("O nome do anexo é obrigatório.")
        if content_type not in ALLOWED_REPORT_CONTENT_TYPES:
            raise ValueError("Formato de anexo não suportado.")
        if not content:
            raise ValueError("O arquivo enviado está vazio.")
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise ValueError("O arquivo excede o limite de 25 MB.")

        storage_key = f"{uuid4().hex}.blob"
        nonce = os.urandom(12)
        ciphertext = AESGCM(self._keys[0]).encrypt(nonce, content, _AAD)
        self._path_for(storage_key).write_bytes(_MAGIC + nonce + ciphertext)
        return StoredAttachment(
            storage_key=storage_key,
            filename=display_name,
            content_type=content_type,
            size_bytes=len(content),
            checksum=f"sha256:{hashlib.sha256(content).hexdigest()}",
        )

    def read(self, storage_key: str) -> bytes:
        blob = self._path_for(storage_key).read_bytes()
        if len(blob) < len(_MAGIC) + 12 + 16 or not blob.startswith(_MAGIC):
            raise ValueError("O anexo armazenado está inválido.")
        nonce = blob[len(_MAGIC) : len(_MAGIC) + 12]
        ciphertext = blob[len(_MAGIC) + 12 :]
        for key in self._keys:
            try:
                return AESGCM(key).decrypt(nonce, ciphertext, _AAD)
            except InvalidTag:
                continue
        raise ValueError("Falha na integridade do anexo armazenado.")

    def delete(self, storage_key: str) -> None:
        self._path_for(storage_key).unlink(missing_ok=True)

    def _path_for(self, storage_key: str) -> Path:
        if not _STORAGE_KEY_PATTERN.fullmatch(storage_key or ""):
            raise ValueError("Identificador de armazenamento inválido.")
        target = (self.base_directory / storage_key).resolve()
        if target.parent != self.base_directory:
            raise ValueError("Caminho de armazenamento inválido.")
        return target
