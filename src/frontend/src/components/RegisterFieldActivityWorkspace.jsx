import { useEffect, useMemo, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import {
  FieldActivityApiError,
  listInvestigatorTasks,
  listTaskActivities,
  registerFieldActivity,
} from '../services/fieldActivitiesApi'
import './AssignTaskForm.css' // Reutiliza a estilização padronizada do sistema

const EMPTY_FORM = {
  taskId: '',
  description: '',
  activityDate: new Date().toISOString().split('T')[0],
  startTime: '09:00',
  endTime: '12:00',
  notes: '',
  location: '',
}

function calculateDuration(start, end) {
  if (!start || !end) return null
  const [sh, sm] = start.split(':').map(Number)
  const [eh, em] = end.split(':').map(Number)
  if (isNaN(sh) || isNaN(sm) || isNaN(eh) || isNaN(em)) return null

  const startMin = sh * 60 + sm
  const endMin = eh * 60 + em
  const diff = endMin - startMin

  if (diff <= 0) {
    return { valid: false, message: 'O horário de término deve ser posterior ao horário de início.' }
  }

  const hours = Math.floor(diff / 60)
  const minutes = diff % 60
  const decimal = (diff / 60).toFixed(2)
  return {
    valid: true,
    hours,
    minutes,
    decimal,
    text: `${hours}h ${minutes > 0 ? `${minutes}min ` : ''}(${decimal} horas)`,
  }
}

export default function RegisterFieldActivityWorkspace() {
  const { user, token } = useAuth()
  // ID do investigador logado ou fallback
  const investigatorId =
    user?.id || (user?.email === 'investigador@investicore.dev' ? 4 : null)

  const [tasks, setTasks] = useState([])
  const [selectedTaskId, setSelectedTaskId] = useState('')
  const [activities, setActivities] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [submitting, setSubmitting] = useState(false)
  const [loadingTasks, setLoadingTasks] = useState(true)
  const [error, setError] = useState('')
  const [successMessage, setSuccessMessage] = useState('')

  // Carrega as tarefas atribuídas ao investigador
  useEffect(() => {
    let ignore = false
    listInvestigatorTasks(token, investigatorId)
      .then((data) => {
        if (!ignore) {
          setTasks(data)
          if (data.length > 0) {
            setSelectedTaskId(String(data[0].id))
            setForm((prev) => ({ ...prev, taskId: String(data[0].id) }))
          }
        }
      })
      .catch((err) => {
        if (!ignore) {
          setError(
            err instanceof FieldActivityApiError
              ? err.message
              : 'Erro ao carregar tarefas do investigador.',
          )
        }
      })
      .finally(() => {
        if (!ignore) setLoadingTasks(false)
      })

    return () => {
      ignore = true
    }
  }, [token, investigatorId])

  // Carrega as atividades da tarefa selecionada
  useEffect(() => {
    let ignore = false
    if (selectedTaskId) {
      listTaskActivities(token, selectedTaskId)
        .then((data) => {
          if (!ignore) setActivities(data)
        })
        .catch(() => {
          if (!ignore) setActivities([])
        })
    }

    return () => {
      ignore = true
    }
  }, [token, selectedTaskId])

  const handleTaskChange = (taskId) => {
    setSelectedTaskId(taskId)
    setForm((prev) => ({ ...prev, taskId }))
    setError('')
    setSuccessMessage('')
  }

  const duration = useMemo(
    () => calculateDuration(form.startTime, form.endTime),
    [form.startTime, form.endTime],
  )

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setSuccessMessage('')

    if (!form.taskId) {
      setError('Por favor, selecione uma tarefa para registrar a atividade.')
      return
    }

    if (!form.description.trim()) {
      setError('A descrição da atividade é obrigatória.')
      return
    }

    if (!form.activityDate) {
      setError('A data da atividade é obrigatória.')
      return
    }

    if (!form.startTime || !form.endTime) {
      setError('Informe os horários de início e término.')
      return
    }

    if (duration && !duration.valid) {
      setError(duration.message)
      return
    }

    if (!investigatorId) {
      setError('Não foi possível identificar o investigador logado.')
      return
    }

    setSubmitting(true)

    try {
      const created = await registerFieldActivity({
        token,
        taskId: form.taskId,
        investigatorId,
        description: form.description,
        activityDate: form.activityDate,
        startTime: form.startTime,
        endTime: form.endTime,
        notes: form.notes,
        location: form.location,
      })

      setSuccessMessage(
        `Atividade "${created.description}" registrada com sucesso! (${created.hours_spent}h contabilizadas)`,
      )

      // Atualiza listagem de atividades da tarefa
      const updated = await listTaskActivities(token, form.taskId)
      setActivities(updated)

      // Limpa os campos mantendo tarefa e data
      setForm((prev) => ({
        ...EMPTY_FORM,
        taskId: prev.taskId,
        activityDate: prev.activityDate,
        startTime: prev.startTime,
        endTime: prev.endTime,
      }))
    } catch (err) {
      if (err.status === 409 || (err.message && err.message.toLowerCase().includes('conflito de horário'))) {
        setError(
          `⚠️ Conflito de Horário (RNF-CON-03): Já existe uma atividade registrada para você com sobreposição no período de ${form.startTime} às ${form.endTime} na data ${form.activityDate}. Por favor, ajuste os horários.`,
        )
      } else {
        setError(
          err instanceof FieldActivityApiError
            ? err.message
            : 'Não foi possível registrar a atividade de campo.',
        )
      }
    } finally {
      setSubmitting(false)
    }
  }

  const selectedTask = tasks.find((t) => String(t.id) === String(selectedTaskId))
  const totalHoras = activities.reduce((acc, curr) => acc + (curr.hours_spent || 0), 0)

  return (
    <div className="assign-task-page">
      <form className="assign-task-form" onSubmit={handleSubmit} noValidate>
        <h2>Registrar Atividades de Campo (RF10 · UC10)</h2>
        <p className="assign-task-intro">
          Permite ao investigador registrar notas de campo e tempo gasto em tarefas operacionais,
          garantindo o controle de jornada e a não sobreposição de horários (RNF-CON-03).
        </p>

        {error && (
          <div className="assign-task-banner-error" role="alert">
            {error}
          </div>
        )}

        {successMessage && (
          <div className="assign-task-banner-success" role="status">
            {successMessage}
          </div>
        )}

        <div className="assign-task-field">
          <label htmlFor="activity-task">Tarefa Designada *</label>
          <select
            id="activity-task"
            value={form.taskId}
            onChange={(e) => handleTaskChange(e.target.value)}
            disabled={loadingTasks || tasks.length === 0}
            required
          >
            {tasks.length === 0 ? (
              <option value="">
                {loadingTasks ? 'Carregando tarefas...' : 'Nenhuma tarefa atribuída encontrada'}
              </option>
            ) : (
              tasks.map((task) => (
                <option key={task.id} value={task.id}>
                  #{task.id} - {task.title || task.description} (Status: {task.status} | Prazo: {task.deadline})
                </option>
              ))
            )}
          </select>
          {selectedTask && (
            <small style={{ color: '#4b5563', marginTop: '4px' }}>
              Caso associado: <strong>#{selectedTask.case_id || 'N/A'}</strong> | Prioridade:{' '}
              <strong>{selectedTask.priority}</strong>
            </small>
          )}
        </div>

        <div className="assign-task-field">
          <label htmlFor="activity-description">Descrição da Atividade *</label>
          <input
            id="activity-description"
            type="text"
            placeholder="Ex: Campana no endereço alvo, entrevista de testemunha, busca de placas..."
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            required
          />
        </div>

        <div className="assign-task-field-row">
          <div className="assign-task-field">
            <label htmlFor="activity-date">Data da Atividade *</label>
            <input
              id="activity-date"
              type="date"
              value={form.activityDate}
              onChange={(e) => setForm({ ...form, activityDate: e.target.value })}
              required
            />
          </div>

          <div className="assign-task-field">
            <label htmlFor="activity-start-time">Horário Inicial *</label>
            <input
              id="activity-start-time"
              type="time"
              value={form.startTime}
              onChange={(e) => setForm({ ...form, startTime: e.target.value })}
              required
            />
          </div>

          <div className="assign-task-field">
            <label htmlFor="activity-end-time">Horário Final *</label>
            <input
              id="activity-end-time"
              type="time"
              value={form.endTime}
              onChange={(e) => setForm({ ...form, endTime: e.target.value })}
              required
            />
          </div>
        </div>

        {duration && (
          <div
            style={{
              padding: '8px 12px',
              borderRadius: '6px',
              marginBottom: '16px',
              fontSize: '14px',
              background: duration.valid ? '#f0fdf4' : '#fef2f2',
              border: `1px solid ${duration.valid ? '#86efac' : '#fca5a5'}`,
              color: duration.valid ? '#166534' : '#991b1b',
            }}
          >
            {duration.valid ? (
              <span>⏱️ Duração calculada: <strong>{duration.text}</strong></span>
            ) : (
              <span>⚠️ {duration.message}</span>
            )}
          </div>
        )}

        <div className="assign-task-field">
          <label htmlFor="activity-location">Local da Diligência / Atividade (opcional)</label>
          <input
            id="activity-location"
            type="text"
            placeholder="Ex: Av. Paulista, 1000 - São Paulo/SP"
            value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })}
          />
        </div>

        <div className="assign-task-field">
          <label htmlFor="activity-notes">Notas de Campo e Observações (opcional)</label>
          <textarea
            id="activity-notes"
            rows="3"
            placeholder="Anotações operacionais, indivíduos avistados, veículos, circunstâncias relevantes..."
            value={form.notes}
            onChange={(e) => setForm({ ...form, notes: e.target.value })}
          />
        </div>

        <button
          type="submit"
          className="assign-task-submit"
          disabled={submitting || tasks.length === 0}
        >
          {submitting ? 'Registrando Atividade...' : 'Registrar Atividade de Campo'}
        </button>
      </form>

      <div className="assign-task-list">
        <h3>
          Atividades Registradas na Tarefa
          {selectedTaskId ? ` (Tarefa #${selectedTaskId})` : ''}
        </h3>

        {activities.length === 0 ? (
          <p style={{ color: '#6b7280', margin: 0, fontStyle: 'italic' }}>
            Nenhuma atividade de campo registrada para esta tarefa até o momento.
          </p>
        ) : (
          <>
            <ul>
              {activities.map((act) => (
                <li
                  key={act.id}
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '6px',
                    padding: '12px',
                    background: '#fafafa',
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'baseline',
                    }}
                  >
                    <strong>{act.description}</strong>
                    <span
                      style={{
                        background: '#e0f2fe',
                        color: '#0369a1',
                        padding: '2px 8px',
                        borderRadius: '4px',
                        fontSize: '13px',
                        fontWeight: 600,
                      }}
                    >
                      {act.hours_spent}h gastas
                    </span>
                  </div>

                  <div style={{ fontSize: '13px', color: '#4b5563' }}>
                    📅 <strong>Data:</strong> {act.activity_date} | ⏰{' '}
                    <strong>Horário:</strong> {act.start_time.slice(0, 5)} às{' '}
                    {act.end_time.slice(0, 5)}
                    {act.location && (
                      <span style={{ marginLeft: '12px' }}>
                        📍 <strong>Local:</strong> {act.location}
                      </span>
                    )}
                  </div>

                  {act.notes && (
                    <div
                      style={{
                        fontSize: '13px',
                        color: '#374151',
                        background: '#ffffff',
                        padding: '6px 10px',
                        borderRadius: '6px',
                        border: '1px solid #e5e7eb',
                        marginTop: '4px',
                      }}
                    >
                      📝 <em>"{act.notes}"</em>
                    </div>
                  )}
                </li>
              ))}
            </ul>

            <div
              style={{
                marginTop: '16px',
                paddingTop: '12px',
                borderTop: '2px solid #e5e7eb',
                display: 'flex',
                justifyContent: 'space-between',
                fontWeight: 'bold',
              }}
            >
              <span>Total de atividades registradas: {activities.length}</span>
              <span>Total de horas apuradas: {totalHoras.toFixed(2)}h</span>
            </div>
          </>
        )}
      </div>
    </div>
  )
}