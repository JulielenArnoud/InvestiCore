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

# As regras de validação ficam na cadeia de responsabilidade (evidence_validation).
# Os nomes abaixo continuam exportados aqui para não quebrar quem já os importa.
from app.domain.evidence_validation import (  # noqa: F401
    ALLOWED_CONTENT_TYPES,
    MAX_FILE_SIZE_BYTES,
    ArquivoEvidencia,
    CorruptedFileError,
    FileTooLargeError,
    UnsupportedFileTypeError,
    montar_cadeia_validacao_evidencia,
)

# A cadeia não guarda estado de cada envio, então uma única instância é reutilizada.
_CADEIA_VALIDACAO = montar_cadeia_validacao_evidencia()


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
        # Chain of Responsibility: o arquivo percorre os elos de validação do UC16.
        _CADEIA_VALIDACAO.validar(
            ArquivoEvidencia(
                filename=self.filename,
                content_type=self.content_type,
                content=self.content,
            )
        )
        filename = self.filename.strip()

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