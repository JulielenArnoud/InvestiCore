"""Testes dos casos de uso de Entidade Investigada e vínculo com dossiê (RF22 / UC22)."""

import pytest

from app.application.use_cases.create_dossie import CreateDossieInput, CreateDossieUseCase
from app.application.use_cases.create_investigation_request import (
    CreateInvestigationRequestInput,
    CreateInvestigationRequestUseCase,
)
from app.application.use_cases.link_entity_to_dossie import (
    LinkEntityToDossieInput,
    LinkEntityToDossieUseCase,
)
from app.application.use_cases.manage_investigated_entity import (
    CreateInvestigatedEntityInput,
    CreateOrUpdateInvestigatedEntityUseCase,
    DuplicateInvestigatedEntityError,
    UpdateInvestigatedEntityInput,
)
from app.domain.investigated_entity import InvestigatedEntityType
from app.infrastructure.repositories.in_memory_dossie_repository import (
    InMemoryDossieRepository,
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
def dossie_with_no_entities():
    investigation_request_repository = InMemoryInvestigationRequestRepository()
    dossie_repository = InMemoryDossieRepository()

    request = CreateInvestigationRequestUseCase(investigation_request_repository).execute(
        CreateInvestigationRequestInput(case_description="Caso de teste.")
    )
    dossie = CreateDossieUseCase(dossie_repository, investigation_request_repository).execute(
        CreateDossieInput(investigation_request_id=request.id)
    )
    return dossie, dossie_repository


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


def test_link_entity_to_dossie_registers_the_vinculo(dossie_with_no_entities, entity_repository):
    dossie, dossie_repository = dossie_with_no_entities
    entity = CreateOrUpdateInvestigatedEntityUseCase(entity_repository).create(
        CreateInvestigatedEntityInput(name="João da Silva", entity_type=InvestigatedEntityType.PERSON)
    )

    use_case = LinkEntityToDossieUseCase(dossie_repository, entity_repository)
    updated_dossie = use_case.execute(
        LinkEntityToDossieInput(dossie_id=dossie.id, entity_id=entity.id)
    )

    assert entity.id in updated_dossie.linked_entity_ids


def test_linking_the_same_entity_twice_does_not_duplicate_it(
    dossie_with_no_entities, entity_repository
):
    dossie, dossie_repository = dossie_with_no_entities
    entity = CreateOrUpdateInvestigatedEntityUseCase(entity_repository).create(
        CreateInvestigatedEntityInput(name="João da Silva", entity_type=InvestigatedEntityType.PERSON)
    )
    use_case = LinkEntityToDossieUseCase(dossie_repository, entity_repository)

    use_case.execute(LinkEntityToDossieInput(dossie_id=dossie.id, entity_id=entity.id))
    updated_dossie = use_case.execute(
        LinkEntityToDossieInput(dossie_id=dossie.id, entity_id=entity.id)
    )

    assert updated_dossie.linked_entity_ids.count(entity.id) == 1

