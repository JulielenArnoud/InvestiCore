"""Testes do caso de uso Submit Evidence (RF18 / UC16)."""

from uuid import uuid4

import pytest

from app.application.use_cases.create_dossie import CreateDossieInput, CreateDossieUseCase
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
from app.infrastructure.repositories.in_memory_dossie_repository import (
    InMemoryDossieRepository,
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
def existing_dossie():
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossie_repository = InMemoryDossieRepository()

    request = CreateInvestigationRequestUseCase(investigation_request_repository).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.")
    )
    dossie = CreateDossieUseCase(dossie_repository, investigation_request_repository).execute(
        CreateDossieInput(investigation_request_id=request.id)
    )
    return dossie, dossie_repository


@pytest.fixture
def use_case(evidence_repository, existing_dossie) -> SubmitEvidenceUseCase:
    _, dossie_repository = existing_dossie
    return SubmitEvidenceUseCase(evidence_repository, dossie_repository)


def _base_input(dossie_id, **overrides) -> SubmitEvidenceInput:
    defaults = dict(
        dossie_id=dossie_id,
        filename="foto.jpg",
        content_type="image/jpeg",
        content=b"conteudo binario de teste",
        uploaded_by="perito@investicore.dev",
    )
    defaults.update(overrides)
    return SubmitEvidenceInput(**defaults)


def test_main_scenario_submits_evidence_linked_to_dossie(use_case, existing_dossie):
    dossie, _ = existing_dossie

    evidence = use_case.execute(_base_input(dossie.id))

    assert evidence.dossie_id == dossie.id
    assert evidence.filename == "foto.jpg"
    assert evidence.checksum
    assert len(evidence.custody_log) == 1
    assert evidence.custody_log[0].performed_by == "perito@investicore.dev"


def test_evidence_is_saved_and_can_be_found_afterwards(use_case, evidence_repository, existing_dossie):
    dossie, _ = existing_dossie
    evidence = use_case.execute(_base_input(dossie.id))

    found = evidence_repository.find_by_id(evidence.id)

    assert found is not None
    assert found.id == evidence.id
    assert found.content == evidence.content


def test_original_content_is_never_overwritten(use_case, evidence_repository, existing_dossie):
    dossie, _ = existing_dossie
    evidence = use_case.execute(_base_input(dossie.id))

    with pytest.raises(EvidenceAlreadyExistsError):
        evidence_repository.save(evidence)

    assert evidence.verify_integrity() is True


def test_error_scenario_unsupported_file_type_raises_exception(use_case, existing_dossie):
    dossie, _ = existing_dossie

    with pytest.raises(UnsupportedFileTypeError):
        use_case.execute(_base_input(dossie.id, content_type="application/zip"))


def test_error_scenario_empty_file_raises_exception(use_case, existing_dossie):
    dossie, _ = existing_dossie

    with pytest.raises(CorruptedFileError):
        use_case.execute(_base_input(dossie.id, content=b""))


def test_error_scenario_file_too_large_raises_exception(use_case, existing_dossie):
    dossie, _ = existing_dossie
    oversized_content = b"a" * (MAX_FILE_SIZE_BYTES + 1)

    with pytest.raises(FileTooLargeError):
        use_case.execute(_base_input(dossie.id, content=oversized_content))


def test_error_scenario_unknown_dossie_raises_exception(use_case):
    with pytest.raises(ValueError):
        use_case.execute(_base_input(uuid4()))