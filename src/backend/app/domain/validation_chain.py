"""Base genérica do padrão Chain of Responsibility (Cadeia de Responsabilidade)
usada nas validações do InvestiCore.

Cada regra de validação é um elo (handler). A solicitação percorre os elos em
ordem: cada elo verifica apenas a sua regra e, se ela for atendida, repassa a
solicitação ao próximo; se não for, interrompe a cadeia lançando um erro.

As cadeias concretas do sistema reaproveitam esta base:
- validação de evidências (UC16): app/domain/evidence_validation.py
- validação de solicitações de investigação (UC09):
  app/domain/investigation_request_validation.py
- validação da submissão de relatórios (UC02):
  app/application/use_cases/report_submission_validation.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class EloValidacao(ABC, Generic[T]):
    """Handler abstrato: conhece o próximo elo e define o fluxo da cadeia."""

    def __init__(self) -> None:
        self._proximo: EloValidacao[T] | None = None

    def definir_proximo(self, proximo: EloValidacao[T]) -> EloValidacao[T]:
        """Liga o próximo elo e o devolve, permitindo encadear as chamadas:
        ``a.definir_proximo(b).definir_proximo(c)``."""
        self._proximo = proximo
        return proximo

    def validar(self, solicitacao: T) -> None:
        """Aplica a regra deste elo e, se aprovada, repassa ao próximo."""
        self._verificar(solicitacao)
        if self._proximo is not None:
            self._proximo.validar(solicitacao)

    @abstractmethod
    def _verificar(self, solicitacao: T) -> None:
        """Regra específica do elo; lança um erro quando ela não é atendida."""


def encadear(*elos: EloValidacao[T]) -> EloValidacao[T]:
    """Liga os elos na ordem recebida e devolve o primeiro (início da cadeia)."""
    if not elos:
        raise ValueError("A cadeia precisa de pelo menos um elo.")
    for atual, proximo in zip(elos, elos[1:]):
        atual.definir_proximo(proximo)
    return elos[0]
