import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import {
  InvoiceApiError,
  getInvoiceDetail,
  listClientInvoices,
} from '../services/invoicesApi'
import './AssignTaskForm.css' // Reutiliza estilo padrão do sistema

const STATUS_LABELS = {
  ALL: 'Todos os status',
  PENDING: 'Pendente',
  PAID: 'Pago',
  CANCELLED: 'Cancelado',
  OVERDUE: 'Atrasado / Reembolsado',
}

export default function ClientInvoicesWorkspace() {
  const { user } = useAuth()

  // O ID do cliente é obtido do usuário logado (fallback para 1 em desenvolvimento)
  const clientId = user?.id || 1

  const [invoices, setInvoices] = useState([])
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [selectedInvoice, setSelectedInvoice] = useState(null)
  const [loading, setLoading] = useState(true)
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let ignore = false
    const filter = statusFilter === 'ALL' ? null : statusFilter

    listClientInvoices(clientId, filter)
      .then((data) => {
        if (!ignore) {
          setInvoices(data)
          setSelectedInvoice((prev) => {
            if (!prev) return null
            return data.find((i) => i.id === prev.id) || null
          })
        }
      })
      .catch((err) => {
        if (!ignore) {
          setError(
            err instanceof InvoiceApiError
              ? err.message
              : 'Erro ao consultar suas faturas.',
          )
        }
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })

    return () => {
      ignore = true
    }
  }, [clientId, statusFilter])

  const handleSelectInvoice = async (invoiceId) => {
    setLoadingDetail(true)
    setError('')

    try {
      const detail = await getInvoiceDetail(invoiceId, clientId)
      setSelectedInvoice(detail)
    } catch (err) {
      setError(
        err instanceof InvoiceApiError
          ? err.message
          : 'Não foi possível carregar os detalhes da fatura.'
      )
    } finally {
      setLoadingDetail(false)
    }
  }

  return (
    <div className="assign-task-page">
      <div className="assign-task-form">
        <h2>Minhas Faturas (UC14)</h2>
        <p className="assign-task-intro">
          Consulte as faturas geradas exclusivamente para os seus casos contratados e acompanhe os valores e despesas detalhadas.
        </p>

        {error && (
          <div className="assign-task-banner-error" role="alert">
            {error}
          </div>
        )}

        <div className="assign-task-field">
          <label htmlFor="filter-status">Filtrar por Status</label>
          <select
            id="filter-status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            {Object.entries(STATUS_LABELS).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <p style={{ color: '#6b7280', fontStyle: 'italic' }}>Carregando faturas...</p>
        ) : invoices.length === 0 ? (
          <p style={{ color: '#6b7280', fontStyle: 'italic', margin: '20px 0' }}>
            Nenhuma fatura encontrada com os filtros informados.
          </p>
        ) : (
          <div style={{ marginTop: '16px' }}>
            <span style={{ fontSize: '14px', fontWeight: 600, color: '#374151' }}>
              Selecione uma fatura para ver os detalhes:
            </span>
            <ul style={{ listStyle: 'none', padding: 0, marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {invoices.map((inv) => {
                const isSelected = selectedInvoice?.id === inv.id
                return (
                  <li
                    key={inv.id}
                    onClick={() => handleSelectInvoice(inv.id)}
                    style={{
                      padding: '12px 16px',
                      border: isSelected ? '2px solid var(--color-primary, #2563eb)' : '1px solid #d1d5db',
                      borderRadius: '8px',
                      cursor: 'pointer',
                      background: isSelected ? '#eff6ff' : '#ffffff',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      transition: 'all 0.15s ease',
                    }}
                  >
                    <div>
                      <strong>Fatura #{inv.id}</strong> — Caso #{inv.case_id} —{' '}
                      <span style={{ color: '#6b7280' }}>Data: {inv.issue_date}</span>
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
                      <strong style={{ fontSize: '15px' }}>
                        R$ {Number(inv.total_value).toFixed(2)}
                      </strong>
                    </div>
                  </li>
                )
              })}
            </ul>
          </div>
        )}
      </div>

      {loadingDetail && (
        <div className="assign-task-list">
          <p style={{ color: '#6b7280', fontStyle: 'italic', margin: 0 }}>
            Buscando detalhes e despesas da fatura...
          </p>
        </div>
      )}

      {selectedInvoice && !loadingDetail && (
        <div className="assign-task-list">
          <h3>Detalhamento da Fatura #{selectedInvoice.id}</h3>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
              gap: '12px',
              padding: '12px 0',
              borderBottom: '1px solid #e5e7eb',
              marginBottom: '16px',
            }}
          >
            <div>
              <span style={{ fontSize: '12px', color: '#6b7280', display: 'block' }}>Caso</span>
              <strong>#{selectedInvoice.case_id}</strong>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: '#6b7280', display: 'block' }}>Data de Emissão</span>
              <strong>{selectedInvoice.issue_date}</strong>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: '#6b7280', display: 'block' }}>Status do Pagamento</span>
              <strong style={{ color: selectedInvoice.payment_status === 'PAID' ? '#15803d' : '#ca8a04' }}>
                {selectedInvoice.payment_status}
              </strong>
            </div>
            <div>
              <span style={{ fontSize: '12px', color: '#6b7280', display: 'block' }}>Valor Total</span>
              <strong style={{ fontSize: '16px', color: '#111827' }}>
                R$ {Number(selectedInvoice.total_value).toFixed(2)}
              </strong>
            </div>
          </div>

          <h4 style={{ margin: '0 0 10px 0', color: '#374151' }}>
            Despesas Consolidadas nesta Fatura ({selectedInvoice.expenses.length}):
          </h4>

          {selectedInvoice.expenses.length === 0 ? (
            <p style={{ color: '#6b7280', fontStyle: 'italic', margin: 0 }}>
              Esta fatura não possui discriminação de despesas individuais.
            </p>
          ) : (
            <ul>
              {selectedInvoice.expenses.map((exp) => (
                <li
                  key={exp.id}
                  style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
                >
                  <div>
                    <strong>{exp.description}</strong> — <span>{exp.expense_type}</span> —{' '}
                    <span style={{ color: '#6b7280' }}>{exp.date}</span>
                  </div>
                  <strong style={{ color: '#111827' }}>
                    R$ {Number(exp.amount).toFixed(2)}
                  </strong>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  )
}
