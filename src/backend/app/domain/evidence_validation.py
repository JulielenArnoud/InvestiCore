"""Padrão Chain of Responsibility (Cadeia de Responsabilidade) aplicado à
validação de evidências enviadas (RF18 / UC16).

Cada regra de validação é um elo (handler) independente. O arquivo enviado
percorre a cadeia: cada elo verifica uma única regra e, se ela for atendida,
repassa o arquivo ao próximo elo; se não for, interrompe a cadeia lançando o
erro correspondente ao cenário de erro do UC16.

Para incluir uma regra nova (por exemplo, varredura antivírus), basta criar
um novo elo e encaixá-lo em ``montar_cadeia_validacao_evidencia``, sem alterar
a entidade Evidence nem os demais elos.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.validation_chain import EloValidacao, encadear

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


@dataclass(frozen=True)
class ArquivoEvidencia:
    """Dados do arquivo que percorrem a cadeia de validação."""

    filename: str
    content_type: str
    content: bytes


class ValidadorEvidencia(EloValidacao[ArquivoEvidencia]):
    """Elo da cadeia de validação de evidências (herda o fluxo da base genérica)."""


class NomeObrigatorio(ValidadorEvidencia):
    def _verificar(self, arquivo: ArquivoEvidencia) -> None:
        if not (arquivo.filename or "").strip():
            raise ValueError("O nome do arquivo é obrigatório.")


class FormatoPermitido(ValidadorEvidencia):
    """UC16 - Cenário de erro I."""

    def __init__(self, formatos: set[str] | frozenset[str] = frozenset(ALLOWED_CONTENT_TYPES)) -> None:
        super().__init__()
        self._formatos = formatos

    def _verificar(self, arquivo: ArquivoEvidencia) -> None:
        if arquivo.content_type not in self._formatos:
            raise UnsupportedFileTypeError(arquivo.content_type)


class ArquivoNaoVazio(ValidadorEvidencia):
    """UC16 - Cenário de erro II."""

    def _verificar(self, arquivo: ArquivoEvidencia) -> None:
        if not arquivo.content:
            raise CorruptedFileError("O arquivo enviado está vazio ou corrompido.")


class TamanhoMaximo(ValidadorEvidencia):
    """UC16 - Cenário de erro III."""

    def __init__(self, limite_bytes: int = MAX_FILE_SIZE_BYTES) -> None:
        super().__init__()
        self._limite_bytes = limite_bytes

    def _verificar(self, arquivo: ArquivoEvidencia) -> None:
        if len(arquivo.content) > self._limite_bytes:
            raise FileTooLargeError(len(arquivo.content))


def montar_cadeia_validacao_evidencia() -> EloValidacao[ArquivoEvidencia]:
    """Monta a cadeia padrão, na ordem dos cenários do UC16, e devolve o primeiro elo."""
    return encadear(
        NomeObrigatorio(),
        FormatoPermitido(),
        ArquivoNaoVazio(),
        TamanhoMaximo(),
    )
