import pytest

from app.domain.investigation_request import InvestigationRequest
from app.domain.investigation_request_validation import (
    ConsentimentoLGPD,
    DadosSolicitacao,
    DescricaoTamanhoMaximo,
    montar_cadeia_validacao_solicitacao,
)


def _dados(descricao="Suspeita de fraude em contratos", nome=None, consentimento=True):
    return DadosSolicitacao(
        case_description=descricao, client_name=nome, consent_given=consentimento
    )


def test_solicitacao_valida_percorre_toda_a_cadeia():
    montar_cadeia_validacao_solicitacao().validar(_dados(nome="Ana"))


@pytest.mark.parametrize(
    ("dados", "mensagem"),
    [
        (_dados(descricao=""), "obrigatória"),
        (_dados(descricao="12345"), "apenas números"),
        (_dados(descricao="a" * 5001), "no máximo 5000"),
        (_dados(nome="n" * 201), "nome do cliente"),
        (_dados(consentimento=False), "consentir"),
    ],
)
def test_cada_regra_do_uc09_interrompe_a_cadeia(dados, mensagem):
    with pytest.raises(ValueError, match=mensagem):
        montar_cadeia_validacao_solicitacao().validar(dados)


def test_primeiro_elo_que_falha_e_o_que_responde():
    # Só números E sem consentimento: a regra da descrição vem antes.
    with pytest.raises(ValueError, match="apenas números"):
        montar_cadeia_validacao_solicitacao().validar(
            _dados(descricao="999", consentimento=False)
        )


def test_elo_de_tamanho_aceita_limite_configurado():
    elo = DescricaoTamanhoMaximo(limite=10)
    elo.definir_proximo(ConsentimentoLGPD())
    with pytest.raises(ValueError, match="no máximo 10"):
        elo.validar(_dados(descricao="descrição longa demais"))


def test_entidade_usa_a_cadeia_e_normaliza_os_campos():
    request = InvestigationRequest(
        case_description="  Investigar sócio  ",
        client_name="   ",
        consent_given=True,
    )
    assert request.case_description == "Investigar sócio"
    assert request.client_name is None

    with pytest.raises(ValueError, match="consentir"):
        InvestigationRequest(case_description="Investigar sócio")
