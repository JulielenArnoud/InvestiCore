import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { listDossiers } from '../services/dossiersApi'
import { TaskApiError, assignTask, listTasks } from '../services/tasksApi'
import './AssignTaskForm.css'

const PRIORITY_LABELS = {
  low: 'Baixa',
  medium: 'Média',
  high: 'Alta',
}

const EMPTY_FORM = {
  dossierId: '',
  title: '',
  description: '',
  dueDate: '',
  priority: 'medium',
  investigatorId: '',
}

function AssignTaskForm() {
  const { user, token } = useAuth()

  const [dossiers, setDossiers] = useState([])
  const [tasks, setTasks] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [lastCreatedTask, setLastCreatedTask] = useState(null)

  const refreshTasks = useCallback(() => {
    listTasks(token).then(setTasks).catch(() => {})
  }, [token])

  useEffect(() => {
    listDossiers(token).then(setDossiers).catch(() => {})
    refreshTasks()
  }, [refreshTasks, token])

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSubmitting(true)
    setError('')
    setLastCreatedTask(null)

    try {
      const investigatorId = form.investigatorId.trim()

      const created = await assignTask(token, {
        dossierId: form.dossierId,
        title: form.title.trim(),
        description: form.description.trim(),
        dueDate: form.dueDate,
        priority: form.priority,
        investigatorId: investigatorId ? Number(investigatorId) : null,
        // Converte o perfil do usuário ('Head of Investigation') para o formato
        // esperado pela checagem provisória do backend ('head_of_investigation').
        requestedByRole: (user?.role ?? '').trim().toLowerCase().replace(/\s+/g, '_'),
      })

      setLastCreatedTask(created)
      setForm(EMPTY_FORM)
      refreshTasks()
    } catch (err) {
      setError(
        err instanceof TaskApiError ? err.message : 'Não foi possível criar a tarefa.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  const dossierLabel = (dossier) =>
    `${dossier.registration_number} — ${dossier.observations?.slice(0, 40) || 'sem observações'}`

  return (
    <div className="assign-task-page">
      <form className="assign-task-form" onSubmit={handleSubmit} noValidate>
        <h2>Atribuir tarefa</h2>
        <p className="assign-task-intro">
          Escolha o caso e defina a tarefa. A atribuição a um investigador é opcional.
        </p>

        <div className="assign-task-field">
          <label htmlFor="task-dossier">Caso (dossiê)</label>
          <select
            id="task-dossier"
            value={form.dossierId}
            onChange={(event) => setForm({ ...form, dossierId: event.target.value })}
            required
          >
            <option value="">Selecione um dossiê</option>
            {dossiers.map((dossier) => (
              <option key={dossier.id} value={dossier.id}>
                {dossierLabel(dossier)}
              </option>
            ))}
          </select>
        </div>

        <div className="assign-task-field">
          <label htmlFor="task-title">Título</label>
          <input
            id="task-title"
            type="text"
            value={form.title}
            onChange={(event) => setForm({ ...form, title: event.target.value })}
            required
          />
        </div>

        <div className="assign-task-field">
          <label htmlFor="task-description">Descrição (opcional)</label>
          <textarea
            id="task-description"
            rows={4}
            value={form.description}
            onChange={(event) => setForm({ ...form, description: event.target.value })}
          />
        </div>

        <div className="assign-task-field-row">
          <div className="assign-task-field">
            <label htmlFor="task-due-date">Data limite</label>
            <input
              id="task-due-date"
              type="date"
              value={form.dueDate}
              onChange={(event) => setForm({ ...form, dueDate: event.target.value })}
              required
            />
          </div>

          <div className="assign-task-field">
            <label htmlFor="task-priority">Prioridade</label>
            <select
              id="task-priority"
              value={form.priority}
              onChange={(event) => setForm({ ...form, priority: event.target.value })}
            >
              {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="assign-task-field">
          <label htmlFor="task-investigator">ID do investigador (opcional)</label>
          <input
            id="task-investigator"
            type="number"
            step="1"
            min="1"
            placeholder="Deixe em branco para não atribuir agora"
            value={form.investigatorId}
            onChange={(event) =>
              setForm({ ...form, investigatorId: event.target.value })
            }
          />
        </div>

        {error && (
          <div className="assign-task-banner-error" role="alert">
            {error}
          </div>
        )}

        {lastCreatedTask && (
          <div className="assign-task-banner-success" role="status">
            Tarefa criada com status{' '}
            <strong>
              {lastCreatedTask.status === 'pending' ? 'Pendente' : 'Não atribuída'}
            </strong>.
          </div>
        )}

        <button type="submit" className="assign-task-submit" disabled={submitting}>
          {submitting ? 'Salvando...' : 'Criar tarefa'}
        </button>
      </form>

      {tasks.length > 0 && (
        <div className="assign-task-list">
          <h3>Tarefas registradas</h3>
          <ul>
            {tasks.map((task) => (
              <li key={task.id}>
                <strong>{task.title}</strong> — {PRIORITY_LABELS[task.priority]} —{' '}
                {task.status === 'pending' ? 'Pendente' : 'Não atribuída'} — vence em{' '}
                {task.due_date}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

export default AssignTaskForm