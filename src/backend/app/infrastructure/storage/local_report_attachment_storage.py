"""Safe local storage adapter for immutable diligence report attachments."""

import hashlib
import ntpath
import re
from pathlib import Path
from uuid import uuid4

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


class LocalReportAttachmentStorage:
    def __init__(self, base_directory: str | Path) -> None:
        self.base_directory = Path(base_directory).resolve()
        self.base_directory.mkdir(parents=True, exist_ok=True)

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
        target = self._path_for(storage_key)
        target.write_bytes(content)
        return StoredAttachment(
            storage_key=storage_key,
            filename=display_name,
            content_type=content_type,
            size_bytes=len(content),
            checksum=f"sha256:{hashlib.sha256(content).hexdigest()}",
        )

    def read(self, storage_key: str) -> bytes:
        return self._path_for(storage_key).read_bytes()

    def delete(self, storage_key: str) -> None:
        self._path_for(storage_key).unlink(missing_ok=True)

    def _path_for(self, storage_key: str) -> Path:
        if not _STORAGE_KEY_PATTERN.fullmatch(storage_key or ""):
            raise ValueError("Identificador de armazenamento inválido.")
        target = (self.base_directory / storage_key).resolve()
        if target.parent != self.base_directory:
            raise ValueError("Caminho de armazenamento inválido.")
        return target
