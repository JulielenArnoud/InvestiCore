// Serviço responsável por conversar com o endpoint de Faturas da API
// (UC04 / UC14, Issue #29 e #30 no repositório).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class InvoiceApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'InvoiceApiError'
    this.status = status
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)
  let message = 'Não foi possível processar a fatura.'
  if (typeof data?.detail === 'string') {
    message = data.detail
  } else if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
    message = data.detail[0].msg
  }
  return new InvoiceApiError(message, response.status)
}

// Obtém a prévia de faturamento do caso (despesas acumuladas + horas)
export async function getCaseBillingPreview(caseId, hourlyRate = 100) {
  let response

  try {
    response = await fetch(
      `${API_BASE_URL}/api/v1/invoices/preview/${caseId}?hourly_rate=${hourlyRate}`
    )
  } catch {
    throw new InvoiceApiError('Não foi possível carregar a prévia financeira do caso.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Gera a fatura para o caso selecionado (UC04 / Back-Office Analyst)
export async function generateInvoice({ caseId, issueDate, customAmount, hourlyRate }) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/invoices/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        case_id: Number(caseId),
        issue_date: issueDate || undefined,
        custom_amount: customAmount ? Number(customAmount) : null,
        hourly_rate: hourlyRate ? Number(hourlyRate) : 100,
      }),
    })
  } catch {
    throw new InvoiceApiError('Não foi possível conectar à API para gerar a fatura.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista todas as faturas cadastradas (visão Back-Office)
export async function listAllInvoices() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/invoices/all`)
  } catch {
    throw new InvoiceApiError('Não foi possível carregar o histórico de faturas.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista as faturas do cliente autenticado (UC14 / Cliente)
export async function listClientInvoices(clientId, paymentStatus) {
  let response
  const params = new URLSearchParams({ client_id: clientId })
  if (paymentStatus) {
    params.append('payment_status', paymentStatus)
  }

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/invoices/?${params.toString()}`)
  } catch {
    throw new InvoiceApiError('Não foi possível carregar suas faturas.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Obtém o detalhamento da fatura com todas as despesas consolidadas
export async function getInvoiceDetail(invoiceId, clientId) {
  let response

  try {
    response = await fetch(
      `${API_BASE_URL}/api/v1/invoices/${invoiceId}?client_id=${clientId}`
    )
  } catch {
    throw new InvoiceApiError('Não foi possível carregar os detalhes da fatura.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}
