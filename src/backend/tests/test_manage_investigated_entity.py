"""Tests for the Investigated Entity use cases and the link with a dossier (RF22 / UC22)."""

import pytest

from app.application.use_cases.create_dossier import CreateDossierInput, CreateDossierUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.application.use_cases.link_entity_to_dossier import (
    LinkEntityToDossierInput,
    LinkEntityToDossierUseCase,
)
from app.application.use_cases.manage_investigated_entity import (
    CreateInvestigatedEntityInput,
    CreateOrUpdateInvestigatedEntityUseCase,
    DuplicateInvestigatedEntityError,
    UpdateInvestigatedEntityInput,
)
from app.domain.investigated_entity import InvestigatedEntityType
from app.infrastructure.repositories.in_memory_dossier_repository import (
    InMemoryDossierRepository,
)
from app.infrastructure.repositories.in_memory_investigated_entity_repository import (
    InMemoryInvestigatedEntityRepository,
)
from app.infrastructure.repositories.in_memory_investigation_request_repository import (
    InMemoryInvestigationRequestRepository,
)


@pytest.fixture
def entity_repository() -> InMemoryInvestigatedEntityRepository:
    return InMemoryInvestigatedEntityRepository()


@pytest.fixture
def manage_entity_use_case(entity_repository) -> CreateOrUpdateInvestigatedEntityUseCase:
    return CreateOrUpdateInvestigatedEntityUseCase(entity_repository)


@pytest.fixture
def dossier_with_no_entities():
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossier_repository = InMemoryDossierRepository()

    request = CreateInvestigationRequestUseCase(investigation_request_repository).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.", consent_given=True)
    )
    dossier = CreateDossierUseCase(dossier_repository, investigation_request_repository).execute(
        CreateDossierInput(investigation_request_id=request.id)
    )
    return dossier, dossier_repository


def test_main_scenario_creates_investigated_entity(manage_entity_use_case):
    input_data = CreateInvestigatedEntityInput(
        name="João da Silva",
        entity_type=InvestigatedEntityType.PERSON,
        document="12345678900",
    )

    entity = manage_entity_use_case.create(input_data)

    assert entity.name == "João da Silva"
    assert entity.entity_type == InvestigatedEntityType.PERSON
    assert entity.document == "12345678900"


def test_error_scenario_name_without_letters_raises_exception(manage_entity_use_case):
    input_data = CreateInvestigatedEntityInput(
        name="111",
        entity_type=InvestigatedEntityType.PERSON,
    )

    with pytest.raises(ValueError):
        manage_entity_use_case.create(input_data)


def test_error_scenario_duplicate_document_raises_specific_exception(manage_entity_use_case):
    manage_entity_use_case.create(
        CreateInvestigatedEntityInput(
            name="João da Silva",
            entity_type=InvestigatedEntityType.PERSON,
            document="12345678900",
        )
    )

    with pytest.raises(DuplicateInvestigatedEntityError):
        manage_entity_use_case.create(
            CreateInvestigatedEntityInput(
                name="João da Silva Neto",
                entity_type=InvestigatedEntityType.PERSON,
                document="12345678900",
            )
        )


def test_alternative_scenario_edits_existing_entity(manage_entity_use_case):
    entity = manage_entity_use_case.create(
        CreateInvestigatedEntityInput(name="Empresa X", entity_type=InvestigatedEntityType.ORGANIZATION)
    )

    updated = manage_entity_use_case.update(
        UpdateInvestigatedEntityInput(entity_id=entity.id, name="Empresa X Ltda", address="Rua A, 123")
    )

    assert updated.name == "Empresa X Ltda"
    assert updated.address == "Rua A, 123"


def test_link_entity_to_dossier_registers_the_vinculo(dossier_with_no_entities, entity_repository):
    dossier, dossier_repository = dossier_with_no_entities
    entity = CreateOrUpdateInvestigatedEntityUseCase(entity_repository).create(
        CreateInvestigatedEntityInput(name="João da Silva", entity_type=InvestigatedEntityType.PERSON)
    )

    use_case = LinkEntityToDossierUseCase(dossier_repository, entity_repository)
    updated_dossier = use_case.execute(
        LinkEntityToDossierInput(dossier_id=dossier.id, entity_id=entity.id)
    )

    assert entity.id in updated_dossier.linked_entity_ids


def test_linking_the_same_entity_twice_does_not_duplicate_it(
    dossier_with_no_entities, entity_repository
):
    dossier, dossier_repository = dossier_with_no_entities
    entity = CreateOrUpdateInvestigatedEntityUseCase(entity_repository).create(
        CreateInvestigatedEntityInput(name="João da Silva", entity_type=InvestigatedEntityType.PERSON)
    )
    use_case = LinkEntityToDossierUseCase(dossier_repository, entity_repository)

    use_case.execute(LinkEntityToDossierInput(dossier_id=dossier.id, entity_id=entity.id))
    updated_dossier = use_case.execute(
        LinkEntityToDossierInput(dossier_id=dossier.id, entity_id=entity.id)
    )

    assert updated_dossier.linked_entity_ids.count(entity.id) == 1

