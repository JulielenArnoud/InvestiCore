"""
Padrão Strategy aplicado à cobrança de despesas na fatura.

A Invoice (contexto) delega a uma BillingStrategy o cálculo de quanto cada
despesa custa para o cliente. Assim a regra de cobrança pode ser trocada
(por contrato, por cliente, etc.) sem alterar a classe Invoice.
"""
import enum
from decimal import ROUND_HALF_UP, Decimal
from typing import Mapping, Protocol

from app.domain.expense import Expense

_CENTAVOS = Decimal("0.01")


def _arredondar(valor: Decimal) -> Decimal:
    return valor.quantize(_CENTAVOS, rounding=ROUND_HALF_UP)


class BillingStrategy(Protocol):
    """Interface comum a todas as estratégias de cobrança."""

    def calcular(self, despesa: Expense) -> Decimal:
        """Retorna o valor a ser cobrado do cliente por esta despesa."""
        ...


class CobrancaIntegral:
    """Repassa o valor original da despesa, sem acréscimos (comportamento padrão)."""

    def calcular(self, despesa: Expense) -> Decimal:
        return despesa.amount


class CobrancaComTaxaAdministrativa:
    """Acrescenta uma taxa administrativa percentual sobre cada despesa."""

    def __init__(self, percentual: Decimal | str | float = Decimal("0.10")):
        percentual = Decimal(str(percentual))
        if percentual < 0:
            raise ValueError("O percentual da taxa administrativa não pode ser negativo.")
        self.percentual = percentual

    def calcular(self, despesa: Expense) -> Decimal:
        return _arredondar(despesa.amount * (1 + self.percentual))


class CobrancaPorTipo:
    """
    Aplica um multiplicador conforme o tipo da despesa.
    Tipos não mapeados usam o multiplicador padrão.
    """

    def __init__(
        self,
        multiplicadores: Mapping[str, Decimal | str | float],
        padrao: Decimal | str | float = Decimal("1"),
    ):
        convertidos = {tipo.upper(): Decimal(str(m)) for tipo, m in multiplicadores.items()}
        padrao = Decimal(str(padrao))
        if padrao < 0 or any(m < 0 for m in convertidos.values()):
            raise ValueError("Multiplicadores não podem ser negativos.")
        self.multiplicadores = convertidos
        self.padrao = padrao

    def calcular(self, despesa: Expense) -> Decimal:
        tipo = (despesa.expense_type or "").upper()
        multiplicador = self.multiplicadores.get(tipo, self.padrao)
        return _arredondar(despesa.amount * multiplicador)


class TipoCobranca(str, enum.Enum):
    """Regras de cobrança que podem ser escolhidas ao gerar uma fatura."""

    INTEGRAL = "INTEGRAL"
    TAXA_ADMINISTRATIVA = "TAXA_ADMINISTRATIVA"
    POR_TIPO = "POR_TIPO"


# Parâmetros das regras oferecidas pelo sistema.
TAXA_ADMINISTRATIVA_PADRAO = Decimal("0.10")
MULTIPLICADORES_POR_TIPO_PADRAO: Mapping[str, Decimal] = {
    "TRANSPORTE": Decimal("1.20"),
    "HOSPEDAGEM": Decimal("1.15"),
}


def criar_estrategia(tipo: TipoCobranca | str) -> BillingStrategy:
    """Devolve a estratégia concreta correspondente ao tipo de cobrança escolhido."""
    tipo = TipoCobranca(tipo)
    if tipo is TipoCobranca.TAXA_ADMINISTRATIVA:
        return CobrancaComTaxaAdministrativa(TAXA_ADMINISTRATIVA_PADRAO)
    if tipo is TipoCobranca.POR_TIPO:
        return CobrancaPorTipo(MULTIPLICADORES_POR_TIPO_PADRAO)
    return CobrancaIntegral()
