"""Evidence domain entity (RF18 / UC16).

An evidence item is a digital file (image, video, document) submitted
by the forensic expert and linked to a dossier. The original file, once
stored, is never overwritten or modified.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "video/mp4",
    "video/quicktime",
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class UnsupportedFileTypeError(ValueError):
    """UC16 Error Scenario I: unsupported file format."""

    def __init__(self, content_type: str) -> None:
        self.content_type = content_type
        super().__init__(
            f"Formato de arquivo '{content_type}' não suportado. "
            f"Formatos aceitos: {', '.join(sorted(ALLOWED_CONTENT_TYPES))}."
        )


class CorruptedFileError(ValueError):
    """UC16 Error Scenario II: empty or corrupted file."""


class FileTooLargeError(ValueError):
    """UC16 Error Scenario III: file size exceeded."""

    def __init__(self, size: int) -> None:
        self.size = size
        super().__init__(
            f"Arquivo de {size} bytes excede o limite de {MAX_FILE_SIZE_BYTES} bytes."
        )


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class CustodyLogEntry:
    """An event in the evidence's chain of custody."""

    action: str
    performed_by: str
    timestamp: datetime = field(default_factory=_utc_now)


@dataclass(frozen=True)
class Evidence:
    """A digital evidence item linked to a dossier.

    The class is immutable (frozen) and the file content is stored
    as bytes, a natively immutable type in Python, so once the
    evidence is created there is no operation that changes the original
    file. The checksum allows the integrity to be verified at any
    time (verify_integrity).
    """

    dossier_id: UUID
    filename: str
    content_type: str
    content: bytes
    uploaded_by: str
    id: UUID = field(default_factory=uuid4)
    uploaded_at: datetime = field(default_factory=_utc_now)
    checksum: str = field(init=False)
    custody_log: tuple[CustodyLogEntry, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        filename = (self.filename or "").strip()
        if not filename:
            raise ValueError("O nome do arquivo é obrigatório.")

        if self.content_type not in ALLOWED_CONTENT_TYPES:
            raise UnsupportedFileTypeError(self.content_type)

        if not self.content:
            raise CorruptedFileError("O arquivo enviado está vazio ou corrompido.")

        if len(self.content) > MAX_FILE_SIZE_BYTES:
            raise FileTooLargeError(len(self.content))

        # A classe é frozen, então a normalização e o checksum precisam usar
        # object.__setattr__ em vez de atribuição direta.
        object.__setattr__(self, "filename", filename)
        object.__setattr__(self, "checksum", hashlib.sha256(self.content).hexdigest())

        if not self.custody_log:
            entry = CustodyLogEntry(action="uploaded", performed_by=self.uploaded_by)
            object.__setattr__(self, "custody_log", (entry,))

    def verify_integrity(self) -> bool:
        """Checks whether the stored content still matches the original checksum."""

        return hashlib.sha256(self.content).hexdigest() == self.checksum