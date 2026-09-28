import { useEffect, useState } from 'react'
import {
  ExpenseApiError,
  listCases,
  listCaseExpenses,
  registerExpense,
} from '../services/expensesApi'
import './AssignTaskForm.css' // Reutiliza exatamente o mesmo estilo limpo e padronizado do sistema

const EXPENSE_TYPES = [
  { value: 'TRANSPORTE', label: 'Transporte / Deslocamento' },
  { value: 'ALIMENTACAO', label: 'Alimentação' },
  { value: 'HOSPEDAGEM', label: 'Hospedagem' },
  { value: 'CARTORIO', label: 'Cartório / Certidões' },
  { value: 'EQUIPAMENTOS', label: 'Equipamentos' },
  { value: 'OUTROS', label: 'Outros' },
]

const EMPTY_FORM = {
  caseId: '',
  description: '',
  amount: '',
  expenseDate: new Date().toISOString().split('T')[0],
  expenseType: 'OUTROS',
  receiptUrl: '',
}

export default function RegisterExpenseWorkspace() {
  const [cases, setCases] = useState([])
  const [selectedCaseId, setSelectedCaseId] = useState('')
  const [expenses, setExpenses] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [successMessage, setSuccessMessage] = useState('')

  // Carregar casos disponíveis
  useEffect(() => {
    listCases()
      .then((data) => {
        setCases(data)
        if (data.length > 0) {
          setSelectedCaseId(String(data[0].id))
          setForm((prev) => ({ ...prev, caseId: String(data[0].id) }))
        }
      })
      .catch((err) => {
        setError(err instanceof ExpenseApiError ? err.message : 'Erro ao carregar casos.')
      })
  }, [])

  // Carregar despesas do caso selecionado
  useEffect(() => {
    let ignore = false
    if (selectedCaseId) {
      listCaseExpenses(selectedCaseId)
        .then((data) => {
          if (!ignore) setExpenses(data)
        })
        .catch(() => {
          if (!ignore) setExpenses([])
        })
    }

    return () => {
      ignore = true
    }
  }, [selectedCaseId])

  const handleCaseChange = (caseId) => {
    setSelectedCaseId(caseId)
    setForm((prev) => ({ ...prev, caseId }))
    setError('')
    setSuccessMessage('')
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setSuccessMessage('')

    // Validações no frontend
    if (!form.caseId) {
      setError('Por favor, selecione um caso de investigação.')
      return
    }
    if (!form.description.trim()) {
      setError('A descrição da despesa é obrigatória.')
      return
    }
    const parsedAmount = parseFloat(form.amount)
    if (isNaN(parsedAmount) || parsedAmount <= 0) {
      setError('O valor da despesa deve ser um número maior que zero.')
      return
    }
    if (!form.expenseDate) {
      setError('A data da despesa é obrigatória.')
      return
    }

    setSubmitting(true)

    try {
      const created = await registerExpense({
        caseId: form.caseId,
        description: form.description,
        amount: parsedAmount,
        expenseDate: form.expenseDate,
        expenseType: form.expenseType,
        receiptUrl: form.receiptUrl,
      })

      setSuccessMessage(
        `Despesa "${created.description}" de R$ ${created.amount.toFixed(2)} registrada com sucesso!`
      )

      // Atualiza listagem de despesas
      const updatedList = await listCaseExpenses(form.caseId)
      setExpenses(updatedList)

      // Limpa campos do formulário mantendo o caso selecionado e a data
      setForm((prev) => ({
        ...EMPTY_FORM,
        caseId: prev.caseId,
        expenseDate: prev.expenseDate,
      }))
    } catch (err) {
      setError(
        err instanceof ExpenseApiError
          ? err.message
          : 'Não foi possível registrar a despesa.'
      )
    } finally {
      setSubmitting(false)
    }
  }

  const totalDespesas = expenses.reduce((acc, curr) => acc + (curr.amount || 0), 0)

  return (
    <div className="assign-task-page">
      <form className="assign-task-form" onSubmit={handleSubmit} noValidate>
        <h2>Registrar Despesa (UC07)</h2>
        <p className="assign-task-intro">
          Vincule e registre notas de despesas operacionais realizadas no âmbito de um caso de investigação.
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
          <label htmlFor="expense-case">Caso de Investigação</label>
          <select
            id="expense-case"
            value={form.caseId}
            onChange={(e) => handleCaseChange(e.target.value)}
            required
          >
            <option value="">Selecione um caso</option>
            {cases.map((c) => (
              <option key={c.id} value={c.id}>
                #{c.id} - {c.title} ({c.status})
              </option>
            ))}
          </select>
        </div>

        <div className="assign-task-field">
          <label htmlFor="expense-description">Descrição da Despesa *</label>
          <input
            id="expense-description"
            type="text"
            placeholder="Ex: Combustível para campana, taxa de certidão..."
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            required
          />
        </div>

        <div className="assign-task-field-row">
          <div className="assign-task-field">
            <label htmlFor="expense-amount">Valor (R$) *</label>
            <input
              id="expense-amount"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="0,00"
              value={form.amount}
              onChange={(e) => setForm({ ...form, amount: e.target.value })}
              required
            />
          </div>

          <div className="assign-task-field">
            <label htmlFor="expense-date">Data da Despesa *</label>
            <input
              id="expense-date"
              type="date"
              value={form.expenseDate}
              onChange={(e) => setForm({ ...form, expenseDate: e.target.value })}
              required
            />
          </div>
        </div>

        <div className="assign-task-field-row">
          <div className="assign-task-field">
            <label htmlFor="expense-type">Tipo de Despesa</label>
            <select
              id="expense-type"
              value={form.expenseType}
              onChange={(e) => setForm({ ...form, expenseType: e.target.value })}
            >
              {EXPENSE_TYPES.map((type) => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
          </div>

          <div className="assign-task-field">
            <label htmlFor="expense-receipt">Comprovante / Recibo (opcional)</label>
            <input
              id="expense-receipt"
              type="text"
              placeholder="Link ou ID do documento de comprovante"
              value={form.receiptUrl}
              onChange={(e) => setForm({ ...form, receiptUrl: e.target.value })}
            />
          </div>
        </div>

        <button type="submit" className="assign-task-submit" disabled={submitting}>
          {submitting ? 'Registrando...' : 'Registrar Despesa'}
        </button>
      </form>

      <div className="assign-task-list">
        <h3>
          Despesas do Caso Selecionado
          {selectedCaseId ? ` (Caso #${selectedCaseId})` : ''}
        </h3>

        {expenses.length === 0 ? (
          <p style={{ color: '#6b7280', margin: 0, fontStyle: 'italic' }}>
            Nenhuma despesa registrada para este caso até o momento.
          </p>
        ) : (
          <>
            <ul>
              {expenses.map((item) => (
                <li key={item.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <strong>{item.description}</strong> — <span>{item.expense_type}</span> —{' '}
                    <span style={{ color: '#6b7280' }}>{item.date}</span>
                    {item.receipt_url && (
                      <span style={{ display: 'block', fontSize: '13px', color: '#2563eb' }}>
                        📎 Comprovante: {item.receipt_url}
                      </span>
                    )}
                  </div>
                  <div style={{ fontWeight: 600, fontSize: '16px', color: '#111827' }}>
                    R$ {Number(item.amount).toFixed(2)}
                  </div>
                </li>
              ))}
            </ul>
            <div style={{ marginTop: '16px', paddingTop: '12px', borderTop: '2px solid #e5e7eb', display: 'flex', justifyContent: 'space-between', fontWeight: 'bold' }}>
              <span>Total acumulado no caso:</span>
              <span>R$ {totalDespesas.toFixed(2)}</span>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
