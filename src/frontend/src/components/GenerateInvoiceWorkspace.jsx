import { useEffect, useState } from 'react'
import { listCases } from '../services/expensesApi'
import {
  InvoiceApiError,
  generateInvoice,
  getCaseBillingPreview,
  listAllInvoices,
} from '../services/invoicesApi'
import './AssignTaskForm.css' // Reutiliza estilo padrão do sistema

export default function GenerateInvoiceWorkspace() {
  const [cases, setCases] = useState([])
  const [selectedCaseId, setSelectedCaseId] = useState('')
  const [preview, setPreview] = useState(null)
  const [customAmount, setCustomAmount] = useState('')
  const [hourlyRate, setHourlyRate] = useState('100')
  const [issueDate, setIssueDate] = useState(new Date().toISOString().split('T')[0])
  const [invoices, setInvoices] = useState([])

  const [loadingPreview, setLoadingPreview] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [successMessage, setSuccessMessage] = useState('')

  const refreshInvoices = () => {
    listAllInvoices().then(setInvoices).catch(() => {})
  }

  // Carrega casos disponíveis e histórico de faturas
  useEffect(() => {
    listCases()
      .then((data) => {
        setCases(data)
        if (data.length > 0) {
          setSelectedCaseId(String(data[0].id))
        }
      })
      .catch(() => setError('Não foi possível carregar os casos.'))

    refreshInvoices()
  }, [])

  // Carrega a prévia do caso sempre que o caso ou a taxa horária mudar
  useEffect(() => {
    let ignore = false
    if (selectedCaseId) {
      getCaseBillingPreview(selectedCaseId, Number(hourlyRate) || 100)
        .then((data) => {
          if (!ignore) {
            setPreview(data)
            setLoadingPreview(false)
          }
        })
        .catch((err) => {
          if (!ignore) {
            setPreview(null)
            setLoadingPreview(false)
            if (err instanceof InvoiceApiError) {
              setError(err.message)
            }
          }
        })
    }

    return () => {
      ignore = true
    }
  }, [selectedCaseId, hourlyRate])

  const handleGenerate = async (e) => {
    e.preventDefault()
    setError('')
    setSuccessMessage('')

    if (!selectedCaseId) {
      setError('Por favor, selecione um caso para faturar.')
      return
    }

    const valorFinal = customAmount ? parseFloat(customAmount) : preview?.calculated_total
    if (!valorFinal || valorFinal <= 0) {
      setError('O valor da fatura deve ser maior que zero. Lance despesas ou informe um valor manual.')
      return
    }

    setSubmitting(true)

    try {
      const generated = await generateInvoice({
        caseId: selectedCaseId,
        issueDate,
        customAmount: customAmount ? parseFloat(customAmount) : null,
        hourlyRate: Number(hourlyRate) || 100,
      })

      setSuccessMessage(
        `Fatura #${generated.id} gerada com sucesso no valor de R$ ${Number(generated.total_value).toFixed(2)}!`
      )
      setCustomAmount('')
      refreshInvoices()

      // Atualiza a prévia do caso (despesas faturadas não aparecem mais como pendentes)
      getCaseBillingPreview(selectedCaseId, Number(hourlyRate) || 100)
        .then(setPreview)
        .catch(() => setPreview(null))
    } catch (err) {
      setError(
        err instanceof InvoiceApiError ? err.message : 'Falha ao gerar fatura.'
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="assign-task-page">
      <form className="assign-task-form" onSubmit={handleGenerate} noValidate>
        <h2>Gerar Fatura (UC04)</h2>
        <p className="assign-task-intro">
          Consolide as despesas e horas apontadas pelos investigadores para emitir a fatura do caso.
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
          <label htmlFor="invoice-case">Caso de Investigação</label>
          <select
            id="invoice-case"
            value={selectedCaseId}
            onChange={(e) => {
              setSelectedCaseId(e.target.value)
              setError('')
              setSuccessMessage('')
            }}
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

        {loadingPreview ? (
          <p style={{ color: '#6b7280', fontStyle: 'italic' }}>Coletando dados financeiros do caso...</p>
        ) : preview ? (
          <div
            style={{
              background: '#f9fafb',
              padding: '16px',
              borderRadius: '8px',
              border: '1px solid #e5e7eb',
              marginBottom: '20px',
            }}
          >
            <h4 style={{ margin: '0 0 10px 0', color: '#1f2937' }}>
              Dados Coletados para Faturamento:
            </h4>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '14px' }}>
              <div>
                <strong>Despesas Pendentes:</strong> {preview.unbilled_expenses.length} item(ns)
              </div>
              <div>
                <strong>Total Despesas:</strong> R$ {preview.total_expenses_amount.toFixed(2)}
              </div>
              <div>
                <strong>Horas de Campo (UC10):</strong> {preview.total_field_hours} horas
              </div>
              <div>
                <strong>Total Calculado:</strong>{' '}
                <span style={{ color: '#047857', fontWeight: 'bold' }}>
                  R$ {preview.calculated_total.toFixed(2)}
                </span>
              </div>
            </div>

            {preview.unbilled_expenses.length > 0 && (
              <div style={{ marginTop: '12px' }}>
                <span style={{ fontSize: '13px', fontWeight: 'bold', color: '#4b5563' }}>
                  Despesas que serão consolidadas:
                </span>
                <ul style={{ margin: '6px 0 0 0', paddingLeft: '20px', fontSize: '13px' }}>
                  {preview.unbilled_expenses.map((exp) => (
                    <li key={exp.id}>
                      {exp.description} ({exp.expense_type}): R$ {Number(exp.amount).toFixed(2)}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ) : null}

        <div className="assign-task-field-row">
          <div className="assign-task-field">
            <label htmlFor="invoice-hourly-rate">Taxa por Hora (R$)</label>
            <input
              id="invoice-hourly-rate"
              type="number"
              step="10"
              min="0"
              value={hourlyRate}
              onChange={(e) => setHourlyRate(e.target.value)}
            />
          </div>

          <div className="assign-task-field">
            <label htmlFor="invoice-date">Data de Emissão</label>
            <input
              id="invoice-date"
              type="date"
              value={issueDate}
              onChange={(e) => setIssueDate(e.target.value)}
              required
            />
          </div>
        </div>

        <div className="assign-task-field">
          <label htmlFor="invoice-custom-amount">
            Ajuste Manual do Valor Final (R$) — Opcional
          </label>
          <input
            id="invoice-custom-amount"
            type="number"
            step="0.01"
            min="0.01"
            placeholder={
              preview ? `Calculado: R$ ${preview.calculated_total.toFixed(2)}` : '0,00'
            }
            value={customAmount}
            onChange={(e) => setCustomAmount(e.target.value)}
          />
          <small style={{ color: '#6b7280', fontSize: '12px' }}>
            Deixe em branco para usar o total calculado a partir de despesas + horas.
          </small>
        </div>

        <button type="submit" className="assign-task-submit" disabled={submitting}>
          {submitting ? 'Gerando fatura...' : 'Confirmar e Gerar Fatura'}
        </button>
      </form>

      <div className="assign-task-list">
        <h3>Histórico de Faturas Emitidas</h3>
        {invoices.length === 0 ? (
          <p style={{ color: '#6b7280', fontStyle: 'italic', margin: 0 }}>
            Nenhuma fatura emitida ainda.
          </p>
        ) : (
          <ul>
            {invoices.map((inv) => (
              <li
                key={inv.id}
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
              >
                <div>
                  <strong>Fatura #{inv.id}</strong> — Caso #{inv.case_id} —{' '}
                  <span style={{ color: '#6b7280' }}>Emitida em {inv.issue_date}</span>
                </div>
                <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <span
                    style={{
                      padding: '2px 8px',
                      borderRadius: '4px',
                      fontSize: '12px',
                      fontWeight: 600,
                      background: inv.payment_status === 'PAID' ? '#dcfce7' : '#fef9c3',
                      color: inv.payment_status === 'PAID' ? '#166534' : '#854d0e',
                    }}
                  >
                    {inv.payment_status}
                  </span>
                  <span style={{ fontWeight: 'bold', fontSize: '15px' }}>
                    R$ {Number(inv.total_value).toFixed(2)}
                  </span>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
