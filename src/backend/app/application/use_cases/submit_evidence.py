"""Caso de uso: Submit Evidence (RF18 / UC16)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.application.ports.dossie_repository import DossieRepository
from app.application.ports.evidence_repository import EvidenceRepository
from app.domain.evidence import Evidence


@dataclass
class SubmitEvidenceInput:
    """Dados necessários para enviar uma evidência."""

    dossie_id: UUID
    filename: str
    content_type: str
    content: bytes
    uploaded_by: str


class SubmitEvidenceUseCase:
    """Recebe um arquivo de evidência e o vincula a um dossiê existente.

    Corresponde ao cenário principal do UC16. As validações de
    formato, integridade e tamanho (Cenários de Erro I, II e III)
    acontecem dentro da própria entidade Evidence.
    """

    def __init__(
        self,
        evidence_repository: EvidenceRepository,
        dossie_repository: DossieRepository,
    ) -> None:
        self._evidence_repository = evidence_repository
        self._dossie_repository = dossie_repository

    def execute(self, input_data: SubmitEvidenceInput) -> Evidence:
        # Cenário de erro do UC16: o caso/dossiê informado não existe.
        dossie = self._dossie_repository.find_by_id(input_data.dossie_id)
        if dossie is None:
            raise ValueError("Dossiê não encontrado.")

        evidence = Evidence(
            dossie_id=dossie.id,
            filename=input_data.filename,
            content_type=input_data.content_type,
            content=input_data.content,
            uploaded_by=input_data.uploaded_by,
        )
        self._evidence_repository.save(evidence)
        return evidence