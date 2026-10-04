// Serviço responsável por conversar com o endpoint de Tarefa da API
// (RF01 / UC01, ver Issue 22 no backend).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class TaskApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'TaskApiError'
    this.status = status
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)
  const message = typeof data?.detail === 'string' ? data.detail : 'Não foi possível processar a tarefa.'
  return new TaskApiError(message, response.status)
}

// Cria uma tarefa vinculada a um dossiê, atribuindo-a (ou não) a um
// investigador. requestedByRole vem do perfil do usuário logado
// (ver AuthContext), é a checagem provisória até a Issue 17 cobrir
// autorização de verdade no backend.
export async function assignTask({
  dossierId,
  title,
  description,
  dueDate,
  priority,
  investigatorId,
  requestedByRole,
}) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/task-assignments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        dossier_id: dossierId,
        title,
        description: description || '',
        due_date: dueDate,
        priority,
        investigator_id: investigatorId || null,
        requested_by_role: requestedByRole,
      }),
    })
  } catch {
    throw new TaskApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista as tarefas registradas.
export async function listTasks() {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/task-assignments`)
  } catch {
    throw new TaskApiError('Não foi possível carregar as tarefas.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}