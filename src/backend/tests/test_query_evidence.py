"""Testes do caso de uso Query Evidence (RF12 / UC12)."""

from uuid import uuid4

import pytest

from app.application.use_cases.create_dossie import CreateDossieInput, CreateDossieUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.application.use_cases.query_evidence import QueryEvidenceUseCase
from app.application.use_cases.submit_evidence import SubmitEvidenceInput, SubmitEvidenceUseCase
from app.infrastructure.repositories.in_memory_audit_log_repository import (
    InMemoryAuditLogRepository,
)
from app.infrastructure.repositories.in_memory_dossie_repository import (
    InMemoryDossieRepository,
)
from app.infrastructure.repositories.in_memory_evidence_repository import (
    InMemoryEvidenceRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def audit_log_repository() -> InMemoryAuditLogRepository:
    return InMemoryAuditLogRepository()


@pytest.fixture
def evidence_repository() -> InMemoryEvidenceRepository:
    return InMemoryEvidenceRepository()


@pytest.fixture
def existing_evidence(evidence_repository):
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossie_repository = InMemoryDossieRepository()

    request = CreateInvestigationRequestUseCase(investigation_request_repository).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.")
    )
    dossie = CreateDossieUseCase(dossie_repository, investigation_request_repository).execute(
        CreateDossieInput(investigation_request_id=request.id)
    )
    evidence = SubmitEvidenceUseCase(evidence_repository, dossie_repository).execute(
        SubmitEvidenceInput(
            dossie_id=dossie.id,
            filename="foto.jpg",
            content_type="image/jpeg",
            content=b"conteudo binario de teste",
            uploaded_by="perito@investicore.dev",
        )
    )
    return evidence, dossie


@pytest.fixture
def use_case(evidence_repository, audit_log_repository) -> QueryEvidenceUseCase:
    return QueryEvidenceUseCase(evidence_repository, audit_log_repository)


def test_get_evidence_returns_it_and_logs_the_access(use_case, audit_log_repository, existing_evidence):
    evidence, _ = existing_evidence

    found = use_case.get_evidence(evidence.id, accessed_by="investigador@investicore.dev")

    assert found.id == evidence.id
    logs = audit_log_repository.list_by_evidence(evidence.id)
    assert len(logs) == 1
    assert logs[0].accessed_by == "investigador@investicore.dev"
    assert logs[0].action == "viewed"


def test_every_get_call_generates_a_new_log_entry(use_case, audit_log_repository, existing_evidence):
    evidence, _ = existing_evidence

    use_case.get_evidence(evidence.id, accessed_by="perito@investicore.dev")
    use_case.get_evidence(evidence.id, accessed_by="perito@investicore.dev")
    use_case.get_evidence(evidence.id, accessed_by="chefe@investicore.dev")

    logs = audit_log_repository.list_by_evidence(evidence.id)
    assert len(logs) == 3


def test_list_evidences_logs_one_entry_per_evidence_returned(
    use_case, audit_log_repository, existing_evidence
):
    evidence, dossie = existing_evidence

    result = use_case.list_evidences(dossie.id, accessed_by="investigador@investicore.dev")

    assert evidence in result
    logs = audit_log_repository.list_by_evidence(evidence.id)
    assert len(logs) == 1
    assert logs[0].action == "listed"


def test_error_scenario_unknown_evidence_raises_exception_and_logs_nothing(
    use_case, audit_log_repository
):
    missing_id = uuid4()

    with pytest.raises(ValueError):
        use_case.get_evidence(missing_id, accessed_by="perito@investicore.dev")

    assert audit_log_repository.list_by_evidence(missing_id) == []


def test_audit_log_repository_has_no_delete_or_update_method(audit_log_repository):
    # Garante, a nivel de contrato, que nao existe forma de apagar ou
    # editar um log ja criado (RNF-LEG-07/09).
    assert not hasattr(audit_log_repository, "delete")
    assert not hasattr(audit_log_repository, "update")
    assert not hasattr(audit_log_repository, "remove")