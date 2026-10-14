// Serviço responsável por conversar com o endpoint de Despesas da API
// (RF07 / UC07, Issue #28 / #38 no repositório).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class ExpenseApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ExpenseApiError'
    this.status = status
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)
  let message = 'Não foi possível processar a despesa.'
  if (typeof data?.detail === 'string') {
    message = data.detail
  } else if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
    message = data.detail[0].msg
  }
  return new ExpenseApiError(message, response.status)
}

// Lista os casos existentes para o Back-Office Analyst selecionar no formulário
export async function listCases() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/expenses/cases`)
  } catch {
    throw new ExpenseApiError('Não foi possível conectar à API para listar os casos.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Registra uma despesa vinculada a um caso
export async function registerExpense({
  caseId,
  description,
  amount,
  expenseDate,
  expenseType,
  receiptUrl,
}) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/expenses/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        case_id: Number(caseId),
        description: description.trim(),
        amount: Number(amount),
        expense_date: expenseDate,
        expense_type: expenseType || 'OUTROS',
        receipt_url: receiptUrl ? receiptUrl.trim() : null,
      }),
    })
  } catch {
    throw new ExpenseApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista as despesas de um determinado caso
export async function listCaseExpenses(caseId) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/expenses/case/${caseId}`)
  } catch {
    throw new ExpenseApiError('Não foi possível carregar as despesas do caso.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}
