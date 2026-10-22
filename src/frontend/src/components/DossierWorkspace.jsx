import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { listInvestigationRequests } from '../services/investigationRequestsApi'
import {
  DossierApiError,
  createDossier,
  getDossier,
  linkEntityToDossier,
} from '../services/dossiersApi'
import {
  InvestigatedEntityApiError,
  createInvestigatedEntity,
  listInvestigatedEntities,
} from '../services/investigatedEntitiesApi'
import './DossierWorkspace.css'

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

function DossierWorkspace() {
  const { token } = useAuth()

  const [investigationRequests, setInvestigationRequests] = useState([])
  const [selectedRequestId, setSelectedRequestId] = useState('')
  const [observations, setObservations] = useState('')
  const [dossier, setDossier] = useState(null)
  const [creatingDossier, setCreatingDossier] = useState(false)
  const [dossierError, setDossierError] = useState('')

  const [entities, setEntities] = useState([])
  const [entityForm, setEntityForm] = useState(EMPTY_ENTITY_FORM)
  const [entitySubmitting, setEntitySubmitting] = useState(false)
  const [entityError, setEntityError] = useState('')
  const [duplicateEntity, setDuplicateEntity] = useState(null)

  const [selectedExistingEntityId, setSelectedExistingEntityId] = useState('')
  const [linkingExisting, setLinkingExisting] = useState(false)

  useEffect(() => {
    listInvestigationRequests(token).then(setInvestigationRequests).catch(() => {})
    listInvestigatedEntities(token).then(setEntities).catch(() => {})
  }, [token])

  const refreshEntities = () => {
    listInvestigatedEntities(token).then(setEntities).catch(() => {})
  }

  const handleCreateDossier = async (event) => {
    event.preventDefault()
    if (!selectedRequestId) {
      setDossierError('Escolha a solicitação de origem do dossiê.')
      return
    }

    setCreatingDossier(true)
    setDossierError('')

    try {
      const created = await createDossier(token, {
        investigationRequestId: selectedRequestId,
        observations,
      })
      setDossier(created)
    } catch (error) {
      setDossierError(
        error instanceof DossierApiError
          ? error.message
          : 'Não foi possível criar o dossiê.',
      )
    } finally {
      setCreatingDossier(false)
    }
  }

  const refreshDossier = async () => {
    if (!dossier) return
    try {
      const updated = await getDossier(token, dossier.id)
      setDossier(updated)
    } catch {
      // Se a atualização falhar, mantém o dossiê como estava.
    }
  }

  const handleCreateEntity = async (event) => {
    event.preventDefault()
    if (entityForm.name.trim() && !/\p{L}/u.test(entityForm.name)) {
      setDuplicateEntity(null)
      setEntityError('O nome da entidade deve conter letras, não apenas números.')
      return
    }
    setEntitySubmitting(true)
    setEntityError('')
    setDuplicateEntity(null)

    try {
      const created = await createInvestigatedEntity(token, {
        name: entityForm.name.trim(),
        entityType: entityForm.entityType,
        document: entityForm.document.trim(),
        address: entityForm.address.trim(),
      })

      // Cadastro e vínculo são chamadas separadas: se o vínculo falhar, a
      // entidade continua cadastrada, mas sem vínculo com o dossiê.
      await linkEntityToDossier(token, dossier.id, created.id)
      setEntityForm(EMPTY_ENTITY_FORM)
      refreshEntities()
      await refreshDossier()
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
      await linkEntityToDossier(token, dossier.id, duplicateEntity.id)
      setEntityForm(EMPTY_ENTITY_FORM)
      setDuplicateEntity(null)
      setEntityError('')
      await refreshDossier()
    } catch (error) {
      setEntityError(
        error instanceof DossierApiError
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
      await linkEntityToDossier(token, dossier.id, selectedExistingEntityId)
      setSelectedExistingEntityId('')
      await refreshDossier()
    } catch (error) {
      setEntityError(
        error instanceof DossierApiError
          ? error.message
          : 'Não foi possível vincular a entidade.',
      )
    } finally {
      setLinkingExisting(false)
    }
  }

  const linkedEntities = dossier
    ? entities.filter((entity) => dossier.linked_entity_ids.includes(entity.id))
    : []

  const unlinkedEntities = dossier
    ? entities.filter((entity) => !dossier.linked_entity_ids.includes(entity.id))
    : []

  if (!dossier) {
    return (
      <form className="dossier-form" onSubmit={handleCreateDossier} noValidate>
        <h2>Criar dossiê</h2>
        <p className="dossier-intro">
          Escolha a solicitação de investigação que deu origem ao caso para abrir o dossiê.
        </p>

        <div className="dossier-field">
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

        <div className="dossier-field">
          <label htmlFor="observations">Observações iniciais (opcional)</label>
          <textarea
            id="observations"
            rows={4}
            value={observations}
            onChange={(event) => setObservations(event.target.value)}
          />
        </div>

        {dossierError && (
          <div className="dossier-banner-error" role="alert">
            {dossierError}
          </div>
        )}

        <button type="submit" className="dossier-submit" disabled={creatingDossier}>
          {creatingDossier ? 'Criando...' : 'Criar dossiê'}
        </button>
      </form>
    )
  }

  return (
    <div className="dossier-panel">
      <h2>Dossiê {dossier.registration_number}</h2>
      <p className="dossier-intro">
        {linkedEntities.length === 0
          ? 'Nenhuma entidade vinculada ainda.'
          : `${linkedEntities.length} entidade(s) vinculada(s) a este dossiê.`}
      </p>

      {linkedEntities.length > 0 && (
        <ul className="dossier-entity-list">
          {linkedEntities.map((entity) => (
            <li key={entity.id}>
              <strong>{entity.name}</strong> — {ENTITY_TYPE_LABELS[entity.entity_type]}
              {entity.document ? ` · ${entity.document}` : ''}
            </li>
          ))}
        </ul>
      )}

      <hr />

      <form className="dossier-entity-form" onSubmit={handleCreateEntity} noValidate>
        <h3>Cadastrar e vincular entidade</h3>

        <div className="dossier-field">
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

        <div className="dossier-field">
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

        <div className="dossier-field">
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

        <div className="dossier-field">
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
          <div className="dossier-banner-error" role="alert">
            {entityError}
            {duplicateEntity && (
              <button
                type="button"
                className="dossier-secondary-button"
                onClick={handleLinkDuplicate}
                disabled={entitySubmitting}
              >
                Vincular entidade existente ({duplicateEntity.name})
              </button>
            )}
          </div>
        )}

        <button type="submit" className="dossier-submit" disabled={entitySubmitting}>
          {entitySubmitting ? 'Salvando...' : 'Cadastrar e vincular'}
        </button>
      </form>

      {unlinkedEntities.length > 0 && (
        <form className="dossier-link-existing-form" onSubmit={handleLinkExisting}>
          <h3>Ou vincular uma entidade já cadastrada</h3>
          <div className="dossier-field-inline">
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
              className="dossier-secondary-button"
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

export default DossierWorkspace