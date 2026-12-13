import pytest

from app.domain.evidence_validation import (
    ArquivoEvidencia,
    ArquivoNaoVazio,
    CorruptedFileError,
    FileTooLargeError,
    FormatoPermitido,
    NomeObrigatorio,
    TamanhoMaximo,
    UnsupportedFileTypeError,
    ValidadorEvidencia,
    montar_cadeia_validacao_evidencia,
)


def _arquivo(filename="laudo.pdf", content_type="application/pdf", content=b"conteudo"):
    return ArquivoEvidencia(filename=filename, content_type=content_type, content=content)


class ElosVisitados(ValidadorEvidencia):
    """Elo de teste que registra a ordem em que a cadeia foi percorrida."""

    def __init__(self, nome, registro):
        super().__init__()
        self._nome = nome
        self._registro = registro

    def _verificar(self, arquivo):
        self._registro.append(self._nome)


def test_arquivo_valido_percorre_toda_a_cadeia_sem_erro():
    montar_cadeia_validacao_evidencia().validar(_arquivo())


@pytest.mark.parametrize(
    ("arquivo", "erro"),
    [
        (_arquivo(filename="   "), ValueError),
        (_arquivo(content_type="application/x-msdownload"), UnsupportedFileTypeError),
        (_arquivo(content=b""), CorruptedFileError),
    ],
)
def test_cadeia_padrao_interrompe_no_elo_que_falha(arquivo, erro):
    with pytest.raises(erro):
        montar_cadeia_validacao_evidencia().validar(arquivo)


def test_primeiro_elo_que_falha_interrompe_a_cadeia():
    # Formato inválido E arquivo vazio: deve parar no formato (elo anterior).
    with pytest.raises(UnsupportedFileTypeError):
        montar_cadeia_validacao_evidencia().validar(
            _arquivo(content_type="text/plain", content=b"")
        )


def test_definir_proximo_retorna_o_elo_para_encadear_em_ordem():
    registro = []
    inicio = ElosVisitados("a", registro)
    inicio.definir_proximo(ElosVisitados("b", registro)).definir_proximo(
        ElosVisitados("c", registro)
    )

    inicio.validar(_arquivo())

    assert registro == ["a", "b", "c"]


def test_elos_podem_ser_configurados_e_recombinados():
    cadeia = TamanhoMaximo(limite_bytes=4)
    cadeia.definir_proximo(FormatoPermitido({"image/png"}))

    with pytest.raises(FileTooLargeError):
        cadeia.validar(_arquivo(content=b"12345"))
    with pytest.raises(UnsupportedFileTypeError):
        cadeia.validar(_arquivo(content_type="application/pdf", content=b"1234"))
    cadeia.validar(_arquivo(content_type="image/png", content=b"1234"))


def test_cada_elo_funciona_isoladamente():
    with pytest.raises(ValueError):
        NomeObrigatorio().validar(_arquivo(filename=""))
    with pytest.raises(CorruptedFileError):
        ArquivoNaoVazio().validar(_arquivo(content=b""))
    NomeObrigatorio().validar(_arquivo())
    ArquivoNaoVazio().validar(_arquivo())
