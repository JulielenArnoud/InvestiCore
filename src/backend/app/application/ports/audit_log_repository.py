"""Porta (interface) do repositório de Log de Auditoria.

Repare que o contrato só tem append e leituras. Não existe update
nem delete aqui de propósito: nenhuma implementação que siga essa
porta consegue oferecer edição ou remoção de um log já criado.
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.domain.audit_log import AuditLogEntry


class AuditLogRepository(Protocol):
    def append(self, entry: AuditLogEntry) -> None:
        """Adiciona um novo registro de acesso. Não há operação de remoção."""
        ...

    def list_by_evidence(self, evidence_id: UUID) -> list[AuditLogEntry]:
        """Lista os acessos registrados para uma evidência, em ordem cronológica."""
        ...