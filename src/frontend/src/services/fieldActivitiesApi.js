// Serviço responsável pela comunicação com os endpoints de Atividades de Campo
// (RF10 / UC10, Issue #24 no repositório).

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export class FieldActivityApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'FieldActivityApiError'
    this.status = status
  }
}

async function parseError(response) {
  const data = await response.json().catch(() => null)
  let message = 'Não foi possível registrar a atividade de campo.'
  if (typeof data?.detail === 'string') {
    message = data.detail
  } else if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
    message = data.detail[0].msg
  }
  return new FieldActivityApiError(message, response.status)
}

// Lista tarefas atribuídas a um investigador (ou todas as tarefas se ID não informado)
export async function listInvestigatorTasks(investigatorId) {
  let response
  const url = investigatorId
    ? `${API_BASE_URL}/api/v1/tasks/?investigator_id=${investigatorId}`
    : `${API_BASE_URL}/api/v1/tasks/`

  try {
    response = await fetch(url)
  } catch {
    throw new FieldActivityApiError(
      'Não foi possível conectar à API para listar as tarefas.',
    )
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista as atividades de campo de uma tarefa específica
export async function listTaskActivities(taskId) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}/api/v1/tasks/${taskId}/activities`)
  } catch {
    throw new FieldActivityApiError(
      'Não foi possível carregar as atividades da tarefa.',
    )
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Lista todas as atividades já registradas pelo investigador
export async function listMyActivities(investigatorId) {
  let response

  try {
    response = await fetch(
      `${API_BASE_URL}/api/v1/tasks/activities/my?investigator_id=${investigatorId}`,
    )
  } catch {
    throw new FieldActivityApiError(
      'Não foi possível carregar o histórico de atividades.',
    )
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}

// Registra uma atividade de campo vinculada a uma tarefa
export async function registerFieldActivity({
  taskId,
  investigatorId,
  description,
  activityDate,
  startTime,
  endTime,
  notes,
  location,
}) {
  let response

  // Normaliza os horários para o formato HH:MM:SS esperado pelo backend
  const formattedStartTime =
    startTime && startTime.length === 5 ? `${startTime}:00` : startTime
  const formattedEndTime =
    endTime && endTime.length === 5 ? `${endTime}:00` : endTime

  try {
    response = await fetch(
      `${API_BASE_URL}/api/v1/tasks/${taskId}/activities?investigator_id=${investigatorId}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: description.trim(),
          activity_date: activityDate,
          start_time: formattedStartTime,
          end_time: formattedEndTime,
          notes: notes ? notes.trim() : '',
          location: location ? location.trim() : '',
        }),
      },
    )
  } catch {
    throw new FieldActivityApiError('Não foi possível conectar à API.')
  }

  if (!response.ok) {
    throw await parseError(response)
  }

  return response.json()
}
