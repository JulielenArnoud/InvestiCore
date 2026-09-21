import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { listDossies } from '../services/dossiesApi'
import { TaskApiError, assignTask, listTasks } from '../services/tasksApi'
import './AssignTaskForm.css'

const PRIORITY_LABELS = {
  low: 'Baixa',
  medium: 'Média',
  high: 'Alta',
}

const EMPTY_FORM = {
  dossieId: '',
  title: '',
  description: '',
  dueDate: '',
  priority: 'medium',
  investigatorId: '',
}

function AssignTaskForm() {
  const { user } = useAuth()

  const [dossies, setDossies] = useState([])
  const [tasks, setTasks] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [lastCreatedTask, setLastCreatedTask] = useState(null)

  useEffect(() => {
    listDossies().then(setDossies).catch(() => {})
    refreshTasks()
  }, [])

  const refreshTasks = () => {
    listTasks().then(setTasks).catch(() => {})
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSubmitting(true)
    setError('')
    setLastCreatedTask(null)

    try {
      const created = await assignTask({
        dossieId: form.dossieId,
        title: form.title.trim(),
        description: form.description.trim(),
        dueDate: form.dueDate,
        priority: form.priority,
        investigatorId: form.investigatorId.trim(),
        // O perfil vem do usuário logado de verdade (ver
        // AuthContext), convertido para o formato que a API espera
        // (minúsculo, com underscore). Isso substitui o placeholder
        // que era mandado fixo antes do login existir.
        requestedByRole: (user?.role ?? '').toLowerCase(),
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

  const dossieLabel = (dossie) =>
    `${dossie.registration_number} — ${dossie.observations?.slice(0, 40) || 'sem observações'}`

  return (
    <div className="assign-task-page">
      <form className="assign-task-form" onSubmit={handleSubmit} noValidate>
        <h2>Atribuir tarefa</h2>
        <p className="assign-task-intro">
          Escolha o caso e defina a tarefa. A atribuição a um investigador é opcional.
        </p>

        <div className="assign-task-field">
          <label htmlFor="task-dossie">Caso (dossiê)</label>
          <select
            id="task-dossie"
            value={form.dossieId}
            onChange={(event) => setForm({ ...form, dossieId: event.target.value })}
            required
          >
            <option value="">Selecione um dossiê</option>
            {dossies.map((dossie) => (
              <option key={dossie.id} value={dossie.id}>
                {dossieLabel(dossie)}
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
          <label htmlFor="task-investigator">Id do investigador (opcional)</label>
          <input
            id="task-investigator"
            type="text"
            placeholder="Deixe em branco para não atribuir agora"
            value={form.investigatorId}
            onChange={(event) => setForm({ ...form, investigatorId: event.target.value })}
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
            <strong>{lastCreatedTask.status === 'pending' ? 'Pendente' : 'Não atribuída'}</strong>.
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