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

    @classmethod
    def builder(cls) -> "EvidenceBuilder":
        """Retorna uma nova instância do EvidenceBuilder."""
        return EvidenceBuilder()


class EvidenceBuilder:
    """Builder Pattern para montagem e validação consistente da entidade imutável Evidence.

    Responsabilidades do Builder:
    - Normalizar e sanitizar metadados (nome do arquivo, tipo de conteúdo).
    - Montar a cadeia de custódia inicial ou incrementalmente (add_custody_entry).
    - Oferecer passos semânticos como .for_dossier(), .uploaded_by(), .with_file().
    - Validar pré-requisitos antes de instanciar a entidade imutável (frozen).
    """

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> "EvidenceBuilder":
        self._id: UUID | None = None
        self._dossier_id: UUID | None = None
        self._filename: str = ""
        self._content_type: str = ""
        self._content: bytes = b""
        self._uploaded_by: str = ""
        self._uploaded_at: datetime | None = None
        self._custody_log: list[CustodyLogEntry] = []
        return self

    def with_id(self, evidence_id: UUID) -> "EvidenceBuilder":
        self._id = evidence_id
        return self

    def for_dossier(self, dossier_id: UUID) -> "EvidenceBuilder":
        self._dossier_id = dossier_id
        return self

    def with_dossier_id(self, dossier_id: UUID) -> "EvidenceBuilder":
        return self.for_dossier(dossier_id)

    def with_file(
        self,
        filename: str,
        content: bytes,
        content_type: str | None = None,
    ) -> "EvidenceBuilder":
        """Passo composto: configura nome, bytes do arquivo e opcionalmente o tipo MIME."""
        self._filename = (filename or "").strip()
        self._content = content
        if content_type:
            self._content_type = content_type.strip().lower()
        return self

    def with_filename(self, filename: str) -> "EvidenceBuilder":
        self._filename = (filename or "").strip()
        return self

    def with_content(self, content: bytes) -> "EvidenceBuilder":
        self._content = content
        return self

    def with_content_type(self, content_type: str) -> "EvidenceBuilder":
        self._content_type = (content_type or "").strip().lower()
        return self

    def uploaded_by(self, user: str) -> "EvidenceBuilder":
        self._uploaded_by = (user or "").strip()
        return self

    def with_uploaded_by(self, user: str) -> "EvidenceBuilder":
        return self.uploaded_by(user)

    def with_uploaded_at(self, timestamp: datetime) -> "EvidenceBuilder":
        self._uploaded_at = timestamp
        return self

    def add_custody_entry(
        self,
        action: str,
        performed_by: str,
        timestamp: datetime | None = None,
    ) -> "EvidenceBuilder":
        """Adiciona uma entrada explícita à cadeia de custódia durante a montagem."""
        entry = CustodyLogEntry(
            action=action.strip(),
            performed_by=performed_by.strip(),
            timestamp=timestamp or _utc_now(),
        )
        self._custody_log.append(entry)
        return self

    def build(self) -> Evidence:
        if self._dossier_id is None:
            raise ValueError("O ID do dossiê é obrigatório para registrar a evidência.")

        if not self._uploaded_by:
            raise ValueError("O responsável pelo envio da evidência é obrigatório.")

        kwargs: dict = {
            "dossier_id": self._dossier_id,
            "filename": self._filename,
            "content_type": self._content_type,
            "content": self._content,
            "uploaded_by": self._uploaded_by,
        }

        if self._id is not None:
            kwargs["id"] = self._id

        if self._uploaded_at is not None:
            kwargs["uploaded_at"] = self._uploaded_at

        if self._custody_log:
            kwargs["custody_log"] = tuple(self._custody_log)

        return Evidence(**kwargs)

    @classmethod
    def builder(cls) -> "EvidenceBuilder":
        """Retorna uma nova instância do EvidenceBuilder."""
        return EvidenceBuilder()
