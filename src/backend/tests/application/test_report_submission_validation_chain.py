from datetime import date
from decimal import Decimal

import pytest

from app.application.ports.diligence_report_repository import (
    ReportExpenseContext,
    ReportTaskContext,
)
from app.application.use_cases.report_submission_validation import (
    DespesasDoMesmoCaso,
    SubmissaoRelatorio,
    montar_cadeia_validacao_submissao,
)


class RepositorioDespesas:
    def __init__(self, despesas):
        self.despesas = {d.expense_id: d for d in despesas}
        self.consultas = 0

    def get_expense_contexts(self, expense_ids):
        self.consultas += 1
        return [self.despesas[i] for i in expense_ids if i in self.despesas]


def _tarefa(investigador=7, status="in_progress", caso=1):
    return ReportTaskContext(
        task_id=10, case_id=caso, investigator_id=investigador, status=status, title="T"
    )


def _despesa(expense_id, caso=1):
    return ReportExpenseContext(
        expense_id=expense_id,
        case_id=caso,
        description="Despesa",
        amount=Decimal("10.00"),
        expense_date=date(2026, 11, 1),
        expense_type="OUTROS",
    )


def _submissao(task=None, investigador=7, despesas=()):
    return SubmissaoRelatorio(
        task=_tarefa() if task is None else task,
        investigator_id=investigador,
        expense_ids=list(despesas),
    )


@pytest.fixture
def repositorio():
    return RepositorioDespesas([_despesa(1), _despesa(2), _despesa(3, caso=99)])


def test_submissao_valida_percorre_toda_a_cadeia(repositorio):
    montar_cadeia_validacao_submissao(repositorio).validar(_submissao(despesas=[1, 2]))


def test_tarefa_inexistente(repositorio):
    with pytest.raises(LookupError, match="Tarefa não encontrada"):
        montar_cadeia_validacao_submissao(repositorio).validar(
            SubmissaoRelatorio(task=None, investigator_id=7, expense_ids=[])
        )


@pytest.mark.parametrize(
    ("submissao", "erro", "mensagem"),
    [
        (_submissao(investigador=8), PermissionError, "não pertence"),
        (_submissao(task=_tarefa(status="completed")), ValueError, "em andamento"),
        (_submissao(despesas=[1, 1]), ValueError, "duplicadas"),
        (_submissao(despesas=[3]), ValueError, "outro caso"),
        (_submissao(despesas=[404]), ValueError, "inválida"),
    ],
)
def test_cada_regra_do_uc02_interrompe_a_cadeia(repositorio, submissao, erro, mensagem):
    with pytest.raises(erro, match=mensagem):
        montar_cadeia_validacao_submissao(repositorio).validar(submissao)


def test_elos_anteriores_evitam_consulta_ao_repositorio(repositorio):
    # Despesas duplicadas são barradas antes do elo que consulta o banco.
    with pytest.raises(ValueError, match="duplicadas"):
        montar_cadeia_validacao_submissao(repositorio).validar(_submissao(despesas=[3, 3]))
    assert repositorio.consultas == 0


def test_elo_de_despesas_nao_consulta_repositorio_sem_despesas(repositorio):
    DespesasDoMesmoCaso(repositorio).validar(_submissao(despesas=[]))
    assert repositorio.consultas == 0
