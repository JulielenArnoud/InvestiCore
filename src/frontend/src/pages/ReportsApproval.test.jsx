import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ReportsApproval } from './ReportsApproval'
import * as reportsApi from '../services/reportsApi'

vi.mock('../context/AuthContext', () => ({ useAuth: () => ({ token: 'session-token' }) }))
vi.mock('../services/reportsApi', () => ({
  approveReport: vi.fn(),
  getReport: vi.fn(),
  getReportAttachment: vi.fn(),
  listPendingReports: vi.fn(),
  requestReportRevision: vi.fn(),
  ReportsApiError: class ReportsApiError extends Error { constructor(message, status) { super(message); this.status = status } },
}))

const summary = {
  id: 8, task_id: 31, task_title: 'Entrevistar testemunha', case_title: 'Caso Aurora',
  investigator_id: 4, investigator_name: 'Ana Souza', content: 'Relato de campo detalhado.',
  status: 'awaiting_approval', submitted_at: '2026-09-27T12:00:00Z', attachments: [], expenses: [],
}

beforeEach(() => {
  vi.clearAllMocks()
  reportsApi.listPendingReports.mockResolvedValue([summary])
  reportsApi.getReport.mockResolvedValue(summary)
  reportsApi.approveReport.mockResolvedValue({ ...summary, status: 'approved' })
  reportsApi.requestReportRevision.mockResolvedValue({ ...summary, status: 'needs_revision' })
})
afterEach(() => { cleanup(); vi.restoreAllMocks() })

describe('ReportsApproval', () => {
  it('mostra detalhes reais e remove o relatório depois da aprovação', async () => {
    const user = userEvent.setup()
    render(<ReportsApproval />)
    await user.click(await screen.findByRole('button', { name: /Entrevistar testemunha/ }))
    expect(await screen.findByText('Relato de campo detalhado.')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Aprovar relatório' }))
    expect(await screen.findByRole('status')).toHaveTextContent('Relatório aprovado')
    await waitFor(() => expect(screen.queryByRole('button', { name: /Entrevistar testemunha/ })).not.toBeInTheDocument())
  })

  it('exige comentário antes de devolver e atualiza a lista após enviar', async () => {
    const user = userEvent.setup()
    render(<ReportsApproval />)
    await user.click(await screen.findByRole('button', { name: /Entrevistar testemunha/ }))
    await user.click(await screen.findByRole('button', { name: 'Solicitar revisão' }))
    const submit = screen.getByRole('button', { name: 'Enviar para revisão' })
    expect(submit).toBeDisabled()
    await user.type(screen.getByLabelText('Comentário obrigatório'), '  Corrigir a data da entrevista  ')
    expect(submit).toBeEnabled()
    await user.click(submit)
    await waitFor(() => expect(reportsApi.requestReportRevision).toHaveBeenCalledWith(8, 'Corrigir a data da entrevista', 'session-token'))
    expect(await screen.findByRole('status')).toHaveTextContent('devolvido ao investigador')
    expect(screen.queryByRole('button', { name: /Entrevistar testemunha/ })).not.toBeInTheDocument()
  })

  it('trata relatório removido enquanto os detalhes eram abertos sem quebrar a tela', async () => {
    const stale = new reportsApi.ReportsApiError('not found', 404)
    reportsApi.getReport.mockRejectedValueOnce(stale)
    reportsApi.listPendingReports.mockResolvedValueOnce([summary]).mockResolvedValueOnce([])
    render(<ReportsApproval />)
    fireEvent.click(await screen.findByRole('button', { name: /Entrevistar testemunha/ }))
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('não está mais disponível'))
    await waitFor(() => expect(screen.getByText('Tudo em dia')).toBeInTheDocument())
  })

  it('atualiza a lista e informa quando outra pessoa já decidiu o relatório', async () => {
    const user = userEvent.setup()
    reportsApi.approveReport.mockRejectedValueOnce(new reportsApi.ReportsApiError('conflict', 409))
    reportsApi.listPendingReports.mockResolvedValueOnce([summary]).mockResolvedValueOnce([])
    render(<ReportsApproval />)
    await user.click(await screen.findByRole('button', { name: /Entrevistar testemunha/ }))
    await user.click(screen.getByRole('button', { name: 'Aprovar relatório' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('alterado por outra pessoa')
    await waitFor(() => expect(screen.queryByRole('button', { name: /Entrevistar testemunha/ })).not.toBeInTheDocument())
    expect(reportsApi.listPendingReports).toHaveBeenCalledTimes(2)
  })
})
