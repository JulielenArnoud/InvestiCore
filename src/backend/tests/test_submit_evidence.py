"""Tests for the Submit Evidence use case (RF18 / UC16)."""

from uuid import uuid4

import pytest

from app.application.use_cases.create_dossier import CreateDossierInput, CreateDossierUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.application.use_cases.submit_evidence import SubmitEvidenceInput, SubmitEvidenceUseCase
from app.domain.evidence import (
    MAX_FILE_SIZE_BYTES,
    CorruptedFileError,
    FileTooLargeError,
    UnsupportedFileTypeError,
)
from app.infrastructure.repositories.in_memory_dossier_repository import (
    InMemoryDossierRepository,
)
from app.infrastructure.repositories.in_memory_evidence_repository import (
    EvidenceAlreadyExistsError,
    InMemoryEvidenceRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def evidence_repository() -> InMemoryEvidenceRepository:
    return InMemoryEvidenceRepository()


@pytest.fixture
def existing_dossier():
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossier_repository = InMemoryDossierRepository()

    request = CreateInvestigationRequestUseCase(investigation_request_repository).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.", consent_given=True)
    )
    dossier = CreateDossierUseCase(dossier_repository, investigation_request_repository).execute(
        CreateDossierInput(investigation_request_id=request.id)
    )
    return dossier, dossier_repository


@pytest.fixture
def use_case(evidence_repository, existing_dossier) -> SubmitEvidenceUseCase:
    _, dossier_repository = existing_dossier
    return SubmitEvidenceUseCase(evidence_repository, dossier_repository)


def _base_input(dossier_id, **overrides) -> SubmitEvidenceInput:
    defaults = dict(
        dossier_id=dossier_id,
        filename="foto.jpg",
        content_type="image/jpeg",
        content=b"conteudo binario de teste",
        uploaded_by="perito@investicore.dev",
    )
    defaults.update(overrides)
    return SubmitEvidenceInput(**defaults)


def test_main_scenario_submits_evidence_linked_to_dossier(use_case, existing_dossier):
    dossier, _ = existing_dossier

    evidence = use_case.execute(_base_input(dossier.id))

    assert evidence.dossier_id == dossier.id
    assert evidence.filename == "foto.jpg"
    assert evidence.checksum
    assert len(evidence.custody_log) == 1
    assert evidence.custody_log[0].performed_by == "perito@investicore.dev"


def test_evidence_is_saved_and_can_be_found_afterwards(use_case, evidence_repository, existing_dossier):
    dossier, _ = existing_dossier
    evidence = use_case.execute(_base_input(dossier.id))

    found = evidence_repository.find_by_id(evidence.id)

    assert found is not None
    assert found.id == evidence.id
    assert found.content == evidence.content


def test_original_content_is_never_overwritten(use_case, evidence_repository, existing_dossier):
    dossier, _ = existing_dossier
    evidence = use_case.execute(_base_input(dossier.id))

    with pytest.raises(EvidenceAlreadyExistsError):
        evidence_repository.save(evidence)

    assert evidence.verify_integrity() is True


def test_error_scenario_unsupported_file_type_raises_exception(use_case, existing_dossier):
    dossier, _ = existing_dossier

    with pytest.raises(UnsupportedFileTypeError):
        use_case.execute(_base_input(dossier.id, content_type="application/zip"))


def test_error_scenario_empty_file_raises_exception(use_case, existing_dossier):
    dossier, _ = existing_dossier

    with pytest.raises(CorruptedFileError):
        use_case.execute(_base_input(dossier.id, content=b""))


def test_error_scenario_file_too_large_raises_exception(use_case, existing_dossier):
    dossier, _ = existing_dossier
    oversized_content = b"a" * (MAX_FILE_SIZE_BYTES + 1)

    with pytest.raises(FileTooLargeError):
        use_case.execute(_base_input(dossier.id, content=oversized_content))


def test_error_scenario_unknown_dossier_raises_exception(use_case):
    with pytest.raises(ValueError):
        use_case.execute(_base_input(uuid4()))