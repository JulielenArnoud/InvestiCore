from datetime import date
from decimal import Decimal

import pytest

from app.domain.billing_strategies import (
    CobrancaComTaxaAdministrativa,
    CobrancaIntegral,
    CobrancaPorTipo,
)
from app.domain.expense import Expense
from app.domain.invoice import Invoice


def _despesa(valor: str, tipo: str = "OUTROS") -> Expense:
    return Expense(None, "Despesa de teste", Decimal(valor), date(2026, 1, 10), expense_type=tipo)


def _fatura(**kwargs) -> Invoice:
    return Invoice(None, Decimal("0.00"), date(2026, 1, 31), **kwargs)


def test_cobranca_integral_repassa_valor_original():
    assert CobrancaIntegral().calcular(_despesa("150.00")) == Decimal("150.00")


def test_taxa_administrativa_acrescenta_percentual():
    assert CobrancaComTaxaAdministrativa("0.10").calcular(_despesa("200.00")) == Decimal("220.00")


def test_taxa_administrativa_arredonda_para_centavos():
    assert CobrancaComTaxaAdministrativa("0.10").calcular(_despesa("33.33")) == Decimal("36.66")


def test_taxa_administrativa_rejeita_percentual_negativo():
    with pytest.raises(ValueError):
        CobrancaComTaxaAdministrativa("-0.05")


def test_cobranca_por_tipo_usa_multiplicador_do_tipo_e_padrao():
    estrategia = CobrancaPorTipo({"deslocamento": "1.2"})
    assert estrategia.calcular(_despesa("100.00", "DESLOCAMENTO")) == Decimal("120.00")
    assert estrategia.calcular(_despesa("100.00", "ALIMENTACAO")) == Decimal("100.00")


def test_cobranca_por_tipo_rejeita_multiplicador_negativo():
    with pytest.raises(ValueError):
        CobrancaPorTipo({"DESLOCAMENTO": "-1"})


def test_fatura_sem_estrategia_mantem_comportamento_original():
    fatura = _fatura()
    fatura.associar_despesa(_despesa("100.00"))
    fatura.associar_despesa(_despesa("50.00"))
    assert fatura.total_amount == Decimal("150.00")
    assert isinstance(fatura.billing_strategy, CobrancaIntegral)


def test_fatura_usa_estrategia_injetada():
    fatura = _fatura(billing_strategy=CobrancaComTaxaAdministrativa("0.10"))
    despesa = _despesa("100.00")
    fatura.associar_despesa(despesa)
    assert fatura.total_amount == Decimal("110.00")
    assert despesa.is_consolidated
    assert fatura.expenses == [despesa]


def test_fatura_permite_trocar_estrategia_em_tempo_de_execucao():
    fatura = _fatura()
    fatura.associar_despesa(_despesa("100.00"))
    fatura.definir_estrategia_cobranca(CobrancaPorTipo({"HOSPEDAGEM": "1.5"}))
    fatura.associar_despesa(_despesa("100.00", "HOSPEDAGEM"))
    assert fatura.total_amount == Decimal("250.00")
