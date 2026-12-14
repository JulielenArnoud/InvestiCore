"""Padrão Chain of Responsibility aplicado à validação da submissão (e do
reenvio) de relatórios de diligência (UC02 / UC21).

Cada regra é um elo independente. A submissão percorre os elos na ordem abaixo
e a cadeia é interrompida no primeiro elo que falhar:

1. TarefaExiste            - a tarefa informada existe;
2. TarefaDoInvestigador    - a tarefa pertence ao investigador que envia;
3. TarefaEmAndamento       - só tarefas em andamento aceitam relatório;
4. DespesasSemDuplicidade  - a lista de despesas não tem itens repetidos;
5. DespesasDoMesmoCaso     - as despesas existem e são do mesmo caso da tarefa
                             (único elo que consulta o repositório).

A cadeia fica na camada de aplicação porque o último elo depende de um port
de repositório; os demais elos são regras puras.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.diligence_report_repository import (
    DiligenceReportRepository,
    ReportTaskContext,
)
from app.domain.validation_chain import EloValidacao, encadear


@dataclass(frozen=True)
class SubmissaoRelatorio:
    """Dados da submissão que percorrem a cadeia."""

    task: ReportTaskContext | None
    investigator_id: int
    expense_ids: list[int]


class ValidadorSubmissao(EloValidacao[SubmissaoRelatorio]):
    """Elo da cadeia de validação da submissão de relatórios."""


class TarefaExiste(ValidadorSubmissao):
    def _verificar(self, submissao: SubmissaoRelatorio) -> None:
        if submissao.task is None:
            raise LookupError("Tarefa não encontrada.")


class TarefaDoInvestigador(ValidadorSubmissao):
    def _verificar(self, submissao: SubmissaoRelatorio) -> None:
        if submissao.task.investigator_id != submissao.investigator_id:
            raise PermissionError("A tarefa não pertence a este investigador.")


class TarefaEmAndamento(ValidadorSubmissao):
    def _verificar(self, submissao: SubmissaoRelatorio) -> None:
        if submissao.task.status != "in_progress":
            raise ValueError("Somente tarefas em andamento podem ser submetidas.")


class DespesasSemDuplicidade(ValidadorSubmissao):
    def _verificar(self, submissao: SubmissaoRelatorio) -> None:
        if len(submissao.expense_ids) != len(set(submissao.expense_ids)):
            raise ValueError("A lista contém despesas duplicadas.")


class DespesasDoMesmoCaso(ValidadorSubmissao):
    def __init__(self, repository: DiligenceReportRepository) -> None:
        super().__init__()
        self._repository = repository

    def _verificar(self, submissao: SubmissaoRelatorio) -> None:
        if not submissao.expense_ids:
            return
        expenses = self._repository.get_expense_contexts(submissao.expense_ids)
        if len(expenses) != len(submissao.expense_ids) or any(
            expense.case_id != submissao.task.case_id for expense in expenses
        ):
            raise ValueError("Existe despesa inválida ou vinculada a outro caso.")


def montar_cadeia_validacao_submissao(
    repository: DiligenceReportRepository,
) -> EloValidacao[SubmissaoRelatorio]:
    """Monta a cadeia padrão de submissão de relatórios e devolve o primeiro elo."""
    return encadear(
        TarefaExiste(),
        TarefaDoInvestigador(),
        TarefaEmAndamento(),
        DespesasSemDuplicidade(),
        DespesasDoMesmoCaso(repository),
    )
