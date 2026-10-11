import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  approveReport,
  getReport,
  listPendingReports,
  ReportsApiError,
  requestReportRevision,
} from './reportsApi'

afterEach(() => vi.unstubAllGlobals())

describe('reports API', () => {
  it('carrega a lista autenticada de relatórios pendentes', async () => {
    const payload = [{ id: 12, status: 'awaiting_approval' }]
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => payload })
    vi.stubGlobal('fetch', fetchMock)

    await expect(listPendingReports('token')).resolves.toEqual(payload)
    expect(fetchMock).toHaveBeenCalledWith('http://localhost:8000/api/v1/reports/pending', {
      headers: { Authorization: 'Bearer token' },
    })
  })

  it('busca detalhes e aprova pelo id do relatório', async () => {
    const report = { id: 12, status: 'approved' }
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => report })
    vi.stubGlobal('fetch', fetchMock)

    await expect(getReport(12, 'token')).resolves.toEqual(report)
    await expect(approveReport(12, 'token')).resolves.toEqual(report)
    expect(fetchMock.mock.calls.map(([url, options]) => [url, options.method])).toEqual([
      ['http://localhost:8000/api/v1/reports/12', undefined],
      ['http://localhost:8000/api/v1/reports/12/approve', 'POST'],
    ])
  })

  it('envia o comentário de revisão e preserva status em erros de concorrência', async () => {
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, json: async () => ({ id: 12 }) })
      .mockResolvedValueOnce({ ok: false, status: 404, json: async () => ({ detail: 'Relatório não encontrado.' }) })
    vi.stubGlobal('fetch', fetchMock)

    await requestReportRevision(12, 'Corrigir datas', 'token')
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ comment: 'Corrigir datas' })
    const error = approveReport(12, 'token')
    await expect(error).rejects.toMatchObject({ status: 404 })
    await expect(error).rejects.toBeInstanceOf(ReportsApiError)
  })
})
