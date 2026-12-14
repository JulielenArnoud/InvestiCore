import pytest

from app.domain.validation_chain import EloValidacao, encadear


class Registra(EloValidacao[list]):
    """Elo de teste que anota seu nome na lista recebida."""

    def __init__(self, nome):
        super().__init__()
        self.nome = nome

    def _verificar(self, registro):
        registro.append(self.nome)


class Barra(EloValidacao[list]):
    def _verificar(self, registro):
        raise ValueError("barrado")


def test_encadear_percorre_os_elos_na_ordem_recebida():
    registro = []
    encadear(Registra("a"), Registra("b"), Registra("c")).validar(registro)
    assert registro == ["a", "b", "c"]


def test_elo_que_barra_interrompe_a_cadeia():
    registro = []
    cadeia = encadear(Registra("a"), Barra(), Registra("nunca executado"))
    with pytest.raises(ValueError, match="barrado"):
        cadeia.validar(registro)
    assert registro == ["a"]


def test_encadear_com_um_elo_devolve_o_proprio_elo():
    elo = Registra("unico")
    assert encadear(elo) is elo


def test_encadear_sem_elos_e_invalido():
    with pytest.raises(ValueError):
        encadear()
