import { authFetch } from '../lib/api'

const API_PREFIX = '/api/v1'

export class ReportsApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ReportsApiError'
    this.status = status
  }
}

async function request(path, token, options) {
  const response = await authFetch(`${API_PREFIX}${path}`, token, options)
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    throw new ReportsApiError(
      typeof data?.detail === 'string' ? data.detail : 'Não foi possível concluir a operação.',
      response.status,
    )
  }
  return response.json()
}

export const listPendingReports = (token) => request('/reports/pending', token)
export const getReport = (reportId, token) => request(`/reports/${reportId}`, token)
export const approveReport = (reportId, token) =>
  request(`/reports/${reportId}/approve`, token, { method: 'POST' })
export const requestReportRevision = (reportId, comment, token) =>
  request(`/reports/${reportId}/request-revision`, token, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ comment }),
  })

export async function getReportAttachment(url, token) {
  const response = await authFetch(url, token)
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    throw new ReportsApiError(
      typeof data?.detail === 'string' ? data.detail : 'Não foi possível carregar o anexo.',
      response.status,
    )
  }
  return response.blob()
}
