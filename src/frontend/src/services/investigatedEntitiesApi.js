// Serviço responsável por conversar com o endpoint de Entidade
// Investigada da API (RF22 / UC22, ver Issue 21 no backend).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class InvestigatedEntityApiError extends Error {
  constructor(message, status, existingEntity = null) {
    super(message)
    this.name = 'InvestigatedEntityApiError'
    this.status = status
    this.existingEntity = existingEntity
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)

  // No conflito (409), o backend devolve a entidade já existente
  // dentro de detail.existing_entity, para o analista decidir se
  // quer vinculá-la em vez de cadastrar uma nova (UC22, Cenário de
  // Erro I).
  if (response.status === 409 && data?.detail?.existing_entity) {
    return new InvestigatedEntityApiError(
      data.detail.detail,
      response.status,
      data.detail.existing_entity,
    )
  }

  const message = typeof data?.detail === 'string' ? data.detail : 'Não foi possível processar a entidade.'
  return new InvestigatedEntityApiError(message, response.status)
}

// Cadastra uma nova entidade investigada.
export async function createInvestigatedEntity({ name, entityType, document, address }) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/investigated-entities`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name,
        entity_type: entityType,
        document: document || null,
        address: address || null,
      }),
    })
  } catch {
    throw new InvestigatedEntityApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista as entidades já cadastradas, usado para vincular uma
// entidade existente a um dossiê (UC22, Cenário Alternativo I).
export async function listInvestigatedEntities() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/investigated-entities`)
  } catch {
    throw new InvestigatedEntityApiError('Não foi possível carregar as entidades.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

