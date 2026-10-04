"""Entidade de domínio Evidência (RF18 / UC16).

Uma evidência é um arquivo digital (imagem, vídeo, documento) enviado
pelo perito e vinculado a um dossiê. O arquivo original, uma vez
armazenado, nunca é sobrescrito nem alterado.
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
    """Cenário de Erro I do UC16: formato de arquivo não suportado."""

    def __init__(self, content_type: str) -> None:
        self.content_type = content_type
        super().__init__(
            f"Formato de arquivo '{content_type}' não suportado. "
            f"Formatos aceitos: {', '.join(sorted(ALLOWED_CONTENT_TYPES))}."
        )


class CorruptedFileError(ValueError):
    """Cenário de Erro II do UC16: arquivo vazio ou corrompido."""


class FileTooLargeError(ValueError):
    """Cenário de Erro III do UC16: tamanho do arquivo excedido."""

    def __init__(self, size: int) -> None:
        self.size = size
        super().__init__(
            f"Arquivo de {size} bytes excede o limite de {MAX_FILE_SIZE_BYTES} bytes."
        )


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class CustodyLogEntry:
    """Um evento da cadeia de custódia da evidência."""

    action: str
    performed_by: str
    timestamp: datetime = field(default_factory=_utc_now)


@dataclass(frozen=True)
class Evidence:
    """Uma evidência digital vinculada a um dossiê.

    A classe é imutável (frozen) e o conteúdo do arquivo é guardado
    como bytes, um tipo nativamente imutável em Python, então uma vez
    criada a evidência não existe operação que altere o arquivo
    original. O checksum permite conferir a integridade a qualquer
    momento (verify_integrity).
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

        object.__setattr__(self, "filename", filename)
        object.__setattr__(self, "checksum", hashlib.sha256(self.content).hexdigest())

        if not self.custody_log:
            entry = CustodyLogEntry(action="uploaded", performed_by=self.uploaded_by)
            object.__setattr__(self, "custody_log", (entry,))

    def verify_integrity(self) -> bool:
        """Confere se o conteúdo armazenado ainda bate com o checksum original."""

        return hashlib.sha256(self.content).hexdigest() == self.checksum