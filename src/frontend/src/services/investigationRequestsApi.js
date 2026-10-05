// Serviço responsável por conversar com o endpoint de Investigation
// Requests da API (RF09 / UC09, ver Issue 20 no backend).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

import { authFetch } from '../lib/api'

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
export async function createInvestigationRequest({ caseDescription, clientName, consentGiven }) {
  let response

  try {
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
    // Cenário de erro II do UC09. o sistema não conseguiu registrar
    // a solicitação (ex: backend fora do ar, sem rede).
    throw new InvestigationRequestApiError(
      'Não foi possível enviar a solicitação. Verifique sua conexão e tente novamente.',
    )
  }

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    // Cenário de erro I do UC09. dado obrigatório ausente ou inválido.
    const message = data?.detail || 'Não foi possível registrar a solicitação.'
    throw new InvestigationRequestApiError(message, response.status)
  }

  return data
}

// Lista as solicitações registradas, usado pela tela de criação de
// dossiê (Issue 33) para o analista escolher a solicitação de origem.
export async function listInvestigationRequests(token) {
  let response

  try {
    response = await authFetch(`/api/v1/investigation-requests`, token)
  } catch {
    throw new InvestigationRequestApiError('Não foi possível carregar as solicitações.')
  }

  if (!response.ok) {
    throw new InvestigationRequestApiError('Não foi possível carregar as solicitações.', response.status)
  }

  return response.json()
}

