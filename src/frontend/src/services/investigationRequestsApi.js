// Serviço responsável por conversar com o endpoint de Investigation
// Requests da API (RF09 / UC09, ver Issue 20 no backend).

import { API_BASE_URL, authFetch } from '../lib/api'

export class InvestigationRequestApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'InvestigationRequestApiError'
    this.status = status
  }
}

// Envia uma nova solicitação de investigação para o backend.
// caseDescription é obrigatório, clientName é opcional (cliente
// pode preferir não se identificar, conforme o cenário alternativo
// do UC09).
export async function createInvestigationRequest({
  caseDescription,
  clientName,
  consentGiven,
}) {
  let response

  try {
    // Rota pública no backend: usa fetch direto, sem token.
    response = await fetch(`${API_BASE_URL}/api/v1/investigation-requests`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        case_description: caseDescription,
        client_name: clientName || null,
        consent_given: consentGiven,
      }),
    })
  } catch {
    // Cenário de erro II do UC09. O sistema não conseguiu registrar
    // a solicitação (ex.: backend fora do ar, sem rede).
    throw new InvestigationRequestApiError(
      'Não foi possível enviar a solicitação. Verifique sua conexão e tente novamente.',
    )
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    // Cenário de erro I do UC09. Dado obrigatório ausente ou inválido.
    const message =
      data?.detail || 'Não foi possível registrar a solicitação.'
    throw new InvestigationRequestApiError(message, response.status)
  }

  return data
}

// Lista as solicitações registradas, usado pela tela de criação de
// dossiê (Issue 33) para o analista escolher a solicitação de origem.
export async function listInvestigationRequests(token) {
  let response

  try {
    response = await authFetch('/api/v1/investigation-requests', token)
  } catch {
    throw new InvestigationRequestApiError(
      'Não foi possível carregar as solicitações.',
    )
  }

  if (!response.ok) {
    throw new InvestigationRequestApiError(
      'Não foi possível carregar as solicitações.',
      response.status,
    )
  }

  return response.json()
}

// Gestor aceita ou recusa uma solicitação (triagem, RF09 / UC09).
// decision: "accepted" ou "rejected". reason é opcional e só vale na recusa.
export async function decideInvestigationRequest(
  token,
  requestId,
  decision,
  reason,
) {
  let response

  try {
    response = await authFetch(
      `/api/v1/investigation-requests/${requestId}/status`,
      token,
      {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          decision,
          reason: reason?.trim() || null,
        }),
      },
    )
  } catch {
    throw new InvestigationRequestApiError(
      'Não foi possível conectar à API.',
    )
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    let message =
      typeof data?.detail === 'string'
        ? data.detail
        : 'Não foi possível salvar a decisão.'

    if (response.status === 401) {
      message = 'Sua sessão expirou. Entre novamente.'
    }

    if (response.status === 403) {
      message = 'Seu perfil não tem permissão para decidir solicitações.'
    }

    if (response.status === 409) {
      message = 'Esta solicitação já foi decidida. Atualize a lista.'
    }

    throw new InvestigationRequestApiError(message, response.status)
  }

  return data
}
