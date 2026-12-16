"""Padrão Chain of Responsibility aplicado à validação da solicitação de
investigação enviada pelo cliente (RF09 / UC09).

Cada regra do formulário é um elo independente. A solicitação percorre os elos
na ordem abaixo e a cadeia é interrompida no primeiro elo que falhar:

1. DescricaoObrigatoria       - a descrição do caso é obrigatória;
2. DescricaoComTexto          - a descrição não pode ter apenas números;
3. DescricaoTamanhoMaximo     - a descrição tem limite de caracteres;
4. NomeClienteTamanhoMaximo   - o nome do cliente (opcional) tem limite;
5. ConsentimentoLGPD          - o consentimento com o tratamento de dados é obrigatório.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.validation_chain import EloValidacao, encadear

MAX_CASE_DESCRIPTION_LENGTH = 5000
MAX_CLIENT_NAME_LENGTH = 200


@dataclass(frozen=True)
class DadosSolicitacao:
    """Dados da solicitação que percorrem a cadeia (já sem espaços nas pontas)."""

    case_description: str
    client_name: str | None
    consent_given: bool


class ValidadorSolicitacao(EloValidacao[DadosSolicitacao]):
    """Elo da cadeia de validação de solicitações de investigação."""


class DescricaoObrigatoria(ValidadorSolicitacao):
    def _verificar(self, dados: DadosSolicitacao) -> None:
        if not dados.case_description:
            raise ValueError("A descrição do caso é obrigatória.")


class DescricaoComTexto(ValidadorSolicitacao):
    def _verificar(self, dados: DadosSolicitacao) -> None:
        if not any(char.isalpha() for char in dados.case_description):
            raise ValueError("A descrição do caso deve conter texto, não apenas números.")


class DescricaoTamanhoMaximo(ValidadorSolicitacao):
    def __init__(self, limite: int = MAX_CASE_DESCRIPTION_LENGTH) -> None:
        super().__init__()
        self._limite = limite

    def _verificar(self, dados: DadosSolicitacao) -> None:
        if len(dados.case_description) > self._limite:
            raise ValueError(
                f"A descrição do caso deve ter no máximo {self._limite} caracteres."
            )


class NomeClienteTamanhoMaximo(ValidadorSolicitacao):
    def __init__(self, limite: int = MAX_CLIENT_NAME_LENGTH) -> None:
        super().__init__()
        self._limite = limite

    def _verificar(self, dados: DadosSolicitacao) -> None:
        if dados.client_name is not None and len(dados.client_name) > self._limite:
            raise ValueError(
                f"O nome do cliente deve ter no máximo {self._limite} caracteres."
            )


class ConsentimentoLGPD(ValidadorSolicitacao):
    def _verificar(self, dados: DadosSolicitacao) -> None:
        if dados.consent_given is not True:
            raise ValueError(
                "É necessário consentir com o tratamento dos dados para enviar a solicitação."
            )


def montar_cadeia_validacao_solicitacao() -> EloValidacao[DadosSolicitacao]:
    """Monta a cadeia padrão do UC09 e devolve o primeiro elo."""
    return encadear(
        DescricaoObrigatoria(),
        DescricaoComTexto(),
        DescricaoTamanhoMaximo(),
        NomeClienteTamanhoMaximo(),
        ConsentimentoLGPD(),
    )
