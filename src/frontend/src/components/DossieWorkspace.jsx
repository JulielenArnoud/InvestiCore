import { useEffect, useState } from 'react'
import { listInvestigationRequests } from '../services/investigationRequestsApi'
import {
  DossieApiError,
  createDossie,
  getDossie,
  linkEntityToDossie,
} from '../services/dossiesApi'
import {
  InvestigatedEntityApiError,
  createInvestigatedEntity,
  listInvestigatedEntities,
} from '../services/investigatedEntitiesApi'
import './DossieWorkspace.css'

const ENTITY_TYPE_LABELS = {
  person: 'Pessoa',
  organization: 'Organização',
  vehicle: 'Veículo',
  other: 'Outro',
}

const EMPTY_ENTITY_FORM = {
  name: '',
  entityType: 'person',
  document: '',
  address: '',
}

function DossieWorkspace() {
  const [investigationRequests, setInvestigationRequests] = useState([])
  const [selectedRequestId, setSelectedRequestId] = useState('')
  const [observations, setObservations] = useState('')
  const [dossie, setDossie] = useState(null)
  const [creatingDossie, setCreatingDossie] = useState(false)
  const [dossieError, setDossieError] = useState('')

  const [entities, setEntities] = useState([])
  const [entityForm, setEntityForm] = useState(EMPTY_ENTITY_FORM)
  const [entitySubmitting, setEntitySubmitting] = useState(false)
  const [entityError, setEntityError] = useState('')
  const [duplicateEntity, setDuplicateEntity] = useState(null)

  const [selectedExistingEntityId, setSelectedExistingEntityId] = useState('')
  const [linkingExisting, setLinkingExisting] = useState(false)

  useEffect(() => {
    listInvestigationRequests().then(setInvestigationRequests).catch(() => {})
    listInvestigatedEntities().then(setEntities).catch(() => {})
  }, [])

  const refreshEntities = () => {
    listInvestigatedEntities().then(setEntities).catch(() => {})
  }

  const handleCreateDossie = async (event) => {
    event.preventDefault()
    if (!selectedRequestId) {
      setDossieError('Escolha a solicitação de origem do dossiê.')
      return
    }

    setCreatingDossie(true)
    setDossieError('')

    try {
      const created = await createDossie({
        investigationRequestId: selectedRequestId,
        observations,
      })
      setDossie(created)
    } catch (error) {
      setDossieError(
        error instanceof DossieApiError
          ? error.message
          : 'Não foi possível criar o dossiê.',
      )
    } finally {
      setCreatingDossie(false)
    }
  }

  const refreshDossie = async () => {
    if (!dossie) return
    try {
      const updated = await getDossie(dossie.id)
      setDossie(updated)
    } catch {
      // Se a atualização falhar, mantém o dossiê como estava.
    }
  }

  const handleCreateEntity = async (event) => {
    event.preventDefault()
    setEntitySubmitting(true)
    setEntityError('')
    setDuplicateEntity(null)

    try {
      const created = await createInvestigatedEntity({
        name: entityForm.name.trim(),
        entityType: entityForm.entityType,
        document: entityForm.document.trim(),
        address: entityForm.address.trim(),
      })

      await linkEntityToDossie(dossie.id, created.id)
      setEntityForm(EMPTY_ENTITY_FORM)
      refreshEntities()
      await refreshDossie()
    } catch (error) {
      if (error instanceof InvestigatedEntityApiError && error.existingEntity) {
        setDuplicateEntity(error.existingEntity)
        setEntityError(error.message)
      } else {
        setEntityError(
          error instanceof InvestigatedEntityApiError
            ? error.message
            : 'Não foi possível cadastrar a entidade.',
        )
      }
    } finally {
      setEntitySubmitting(false)
    }
  }

  const handleLinkDuplicate = async () => {
    if (!duplicateEntity) return
    setEntitySubmitting(true)
    try {
      await linkEntityToDossie(dossie.id, duplicateEntity.id)
      setEntityForm(EMPTY_ENTITY_FORM)
      setDuplicateEntity(null)
      setEntityError('')
      await refreshDossie()
    } catch (error) {
      setEntityError(
        error instanceof DossieApiError
          ? error.message
          : 'Não foi possível vincular a entidade.',
      )
    } finally {
      setEntitySubmitting(false)
    }
  }

  const handleLinkExisting = async (event) => {
    event.preventDefault()
    if (!selectedExistingEntityId) return

    setLinkingExisting(true)
    try {
      await linkEntityToDossie(dossie.id, selectedExistingEntityId)
      setSelectedExistingEntityId('')
      await refreshDossie()
    } catch (error) {
      setEntityError(
        error instanceof DossieApiError
          ? error.message
          : 'Não foi possível vincular a entidade.',
      )
    } finally {
      setLinkingExisting(false)
    }
  }

  const linkedEntities = dossie
    ? entities.filter((entity) => dossie.linked_entity_ids.includes(entity.id))
    : []

  const unlinkedEntities = dossie
    ? entities.filter((entity) => !dossie.linked_entity_ids.includes(entity.id))
    : []

  if (!dossie) {
    return (
      <form className="dossie-form" onSubmit={handleCreateDossie} noValidate>
        <h2>Criar dossiê</h2>
        <p className="dossie-intro">
          Escolha a solicitação de investigação que deu origem ao caso para abrir o dossiê.
        </p>

        <div className="dossie-field">
          <label htmlFor="investigation-request">Solicitação de origem</label>
          <select
            id="investigation-request"
            value={selectedRequestId}
            onChange={(event) => setSelectedRequestId(event.target.value)}
          >
            <option value="">Selecione uma solicitação</option>
            {investigationRequests.map((request) => (
              <option key={request.id} value={request.id}>
                {request.case_description.slice(0, 60)}
                {request.case_description.length > 60 ? '...' : ''}
              </option>
            ))}
          </select>
        </div>

        <div className="dossie-field">
          <label htmlFor="observations">Observações iniciais (opcional)</label>
          <textarea
            id="observations"
            rows={4}
            value={observations}
            onChange={(event) => setObservations(event.target.value)}
          />
        </div>

        {dossieError && (
          <div className="dossie-banner-error" role="alert">
            {dossieError}
          </div>
        )}

        <button type="submit" className="dossie-submit" disabled={creatingDossie}>
          {creatingDossie ? 'Criando...' : 'Criar dossiê'}
        </button>
      </form>
    )
  }

  return (
    <div className="dossie-panel">
      <h2>Dossiê {dossie.registration_number}</h2>
      <p className="dossie-intro">
        {linkedEntities.length === 0
          ? 'Nenhuma entidade vinculada ainda.'
          : `${linkedEntities.length} entidade(s) vinculada(s) a este dossiê.`}
      </p>

      {linkedEntities.length > 0 && (
        <ul className="dossie-entity-list">
          {linkedEntities.map((entity) => (
            <li key={entity.id}>
              <strong>{entity.name}</strong> — {ENTITY_TYPE_LABELS[entity.entity_type]}
              {entity.document ? ` · ${entity.document}` : ''}
            </li>
          ))}
        </ul>
      )}

      <hr />

      <form className="dossie-entity-form" onSubmit={handleCreateEntity} noValidate>
        <h3>Cadastrar e vincular entidade</h3>

        <div className="dossie-field">
          <label htmlFor="entity-name">Nome</label>
          <input
            id="entity-name"
            type="text"
            value={entityForm.name}
            onChange={(event) =>
              setEntityForm({ ...entityForm, name: event.target.value })
            }
          />
        </div>

        <div className="dossie-field">
          <label htmlFor="entity-type">Tipo</label>
          <select
            id="entity-type"
            value={entityForm.entityType}
            onChange={(event) =>
              setEntityForm({ ...entityForm, entityType: event.target.value })
            }
          >
            {Object.entries(ENTITY_TYPE_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </div>

        <div className="dossie-field">
          <label htmlFor="entity-document">Documento (opcional)</label>
          <input
            id="entity-document"
            type="text"
            value={entityForm.document}
            onChange={(event) =>
              setEntityForm({ ...entityForm, document: event.target.value })
            }
          />
        </div>

        <div className="dossie-field">
          <label htmlFor="entity-address">Endereço (opcional)</label>
          <input
            id="entity-address"
            type="text"
            value={entityForm.address}
            onChange={(event) =>
              setEntityForm({ ...entityForm, address: event.target.value })
            }
          />
        </div>

        {entityError && (
          <div className="dossie-banner-error" role="alert">
            {entityError}
            {duplicateEntity && (
              <button
                type="button"
                className="dossie-secondary-button"
                onClick={handleLinkDuplicate}
                disabled={entitySubmitting}
              >
                Vincular entidade existente ({duplicateEntity.name})
              </button>
            )}
          </div>
        )}

        <button type="submit" className="dossie-submit" disabled={entitySubmitting}>
          {entitySubmitting ? 'Salvando...' : 'Cadastrar e vincular'}
        </button>
      </form>

      {unlinkedEntities.length > 0 && (
        <form className="dossie-link-existing-form" onSubmit={handleLinkExisting}>
          <h3>Ou vincular uma entidade já cadastrada</h3>
          <div className="dossie-field-inline">
            <select
              value={selectedExistingEntityId}
              onChange={(event) => {
                const value = event.target.value
                setSelectedExistingEntityId(value === '' ? '' : Number(value))
              }}
            >
              <option value="">Selecione uma entidade</option>
              {unlinkedEntities.map((entity) => (
                <option key={entity.id} value={entity.id}>
                  {entity.name} ({ENTITY_TYPE_LABELS[entity.entity_type]})
                </option>
              ))}
            </select>
            <button
              type="submit"
              className="dossie-secondary-button"
              disabled={linkingExisting || !selectedExistingEntityId}
            >
              Vincular
            </button>
          </div>
        </form>
      )}
    </div>
  )
}

export default DossieWorkspace