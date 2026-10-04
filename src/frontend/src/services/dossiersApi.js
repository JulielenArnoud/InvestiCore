// Serviço responsável por conversar com o endpoint de Dossiê da API
// (RF03 / UC03, ver Issue 21 no backend).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class DossierApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'DossierApiError'
    this.status = status
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)
  const message = typeof data?.detail === 'string' ? data.detail : 'Não foi possível processar o dossiê.'
  return new DossierApiError(message, response.status)
}

// Cria um dossiê a partir de uma solicitação de investigação já
// existente, conforme o cenário principal do UC03.
export async function createDossier({ investigationRequestId, observations }) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/dossiers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        investigation_request_id: investigationRequestId,
        observations: observations || '',
      }),
    })
  } catch {
    throw new DossierApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Busca um dossiê atualizado, usado depois de vincular uma entidade
// para refletir a lista de vínculos na tela.
export async function getDossier(dossierId) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/dossiers/${dossierId}`)
  } catch {
    throw new DossierApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista os dossiês registrados, usado pela tela de Atribuição de
// Tarefas (Issue 34) para o Chefe de Investigação escolher o caso.
export async function listDossiers() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/dossiers`)
  } catch {
    throw new DossierApiError('Não foi possível carregar os dossiês.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Vincula uma entidade investigada, já cadastrada, ao dossiê
// (UC22, cenário principal e Cenário Alternativo I).
export async function linkEntityToDossier(dossierId, entityId) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/dossiers/${dossierId}/entities`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ entity_id: entityId }),
    })
  } catch {
    throw new DossierApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}