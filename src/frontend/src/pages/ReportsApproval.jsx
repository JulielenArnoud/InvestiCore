import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import {
  approveReport,
  getReport,
  getReportAttachment,
  listPendingReports,
  requestReportRevision,
  ReportsApiError,
} from '../services/reportsApi'
import './ReportsApproval.css'

const money = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })
const date = (value) => new Intl.DateTimeFormat('pt-BR').format(new Date(value))

function AttachmentPreview({ attachment, token }) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState(false)

  useEffect(() => {
    let currentUrl = ''
    let active = true
    getReportAttachment(attachment.download_url, token)
      .then((blob) => {
        if (!active) return
        currentUrl = URL.createObjectURL(blob)
        setUrl(currentUrl)
      })
      .catch(() => active && setError(true))
    return () => {
      active = false
      if (currentUrl) URL.revokeObjectURL(currentUrl)
    }
  }, [attachment.download_url, token])

  if (error) return <p className="report-attachment-error">Anexo indisponível: {attachment.filename}</p>
  if (!url) return <p className="report-attachment-loading">Carregando {attachment.filename}…</p>
  if (attachment.content_type.startsWith('image/')) {
    return <a className="report-image-link" href={url} target="_blank" rel="noreferrer"><img src={url} alt={attachment.filename} /><span>{attachment.filename}</span></a>
  }
  if (attachment.content_type.startsWith('audio/')) {
    return <div className="report-audio"><span>{attachment.filename}</span><audio controls src={url}>Seu navegador não reproduz este áudio.</audio></div>
  }
  return <a className="report-file" href={url} download={attachment.filename}><span aria-hidden="true">↧</span>{attachment.filename}<small>{Math.ceil(attachment.size_bytes / 1024)} KB</small></a>
}

export function ReportsApproval() {
  const { token } = useAuth()
  const [reports, setReports] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [detailLoading, setDetailLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [revisionOpen, setRevisionOpen] = useState(false)
  const [comment, setComment] = useState('')
  const [busy, setBusy] = useState(false)

  const refresh = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setReports(await listPendingReports(token))
    } catch {
      setError('Não foi possível carregar os relatórios pendentes. Verifique sua conexão e tente novamente.')
    } finally {
      setLoading(false)
    }
  }, [token])

  useEffect(() => {
    let active = true
    listPendingReports(token)
      .then((pendingReports) => active && setReports(pendingReports))
      .catch(() => active && setError('Não foi possível carregar os relatórios pendentes. Verifique sua conexão e tente novamente.'))
      .finally(() => active && setLoading(false))
    return () => { active = false }
  }, [token])

  async function openReport(id) {
    setSelected(null)
    setDetailLoading(true)
    setNotice('')
    setError('')
    try {
      setSelected(await getReport(id, token))
    } catch (requestError) {
      if (requestError instanceof ReportsApiError && requestError.status === 404) {
        setNotice('Este relatório não está mais disponível. A lista foi atualizada.')
        await refresh()
      } else {
        setError('Não foi possível abrir os detalhes deste relatório.')
      }
    } finally {
      setDetailLoading(false)
    }
  }

  async function finishReview(action, reviewComment) {
    if (!selected || busy) return
    setBusy(true)
    setError('')
    try {
      if (action === 'approve') await approveReport(selected.id, token)
      else await requestReportRevision(selected.id, reviewComment.trim(), token)
      setNotice(action === 'approve' ? 'Relatório aprovado. A tarefa foi concluída.' : 'Relatório devolvido ao investigador para revisão.')
      setReports((current) => current.filter((report) => report.id !== selected.id))
      setSelected(null)
      setRevisionOpen(false)
      setComment('')
    } catch (requestError) {
      if (requestError instanceof ReportsApiError && requestError.status === 404) {
        setNotice('Este relatório foi removido antes da ação. A lista foi atualizada.')
        setSelected(null)
        setRevisionOpen(false)
        await refresh()
      } else if (requestError instanceof ReportsApiError && requestError.status === 409) {
        setSelected(null)
        setRevisionOpen(false)
        await refresh()
        setError('O relatório já foi alterado por outra pessoa. Atualizamos a lista para você.')
      } else {
        setError('Não foi possível concluir a ação. Tente novamente.')
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="reports-page">
      <header className="reports-hero">
        <div><p className="reports-eyebrow">GESTÃO DA INVESTIGAÇÃO</p><h1>Aprovação de relatórios</h1><p>Revise o material enviado pela equipe antes de concluir cada diligência.</p></div>
        <div className="reports-count"><strong>{reports.length}</strong><span>aguardando aprovação</span></div>
      </header>

      {notice && <p className="reports-notice" role="status">{notice}</p>}
      {error && <p className="reports-error" role="alert">{error}</p>}

      <div className={`reports-workspace${selected ? ' has-selection' : ''}`}>
        <section className="reports-list" aria-label="Relatórios pendentes">
          <div className="reports-list-heading"><div><h2>Pendentes</h2><p>Mais recentes primeiro</p></div><button className="reports-refresh" onClick={refresh} disabled={loading} aria-label="Atualizar lista">↻</button></div>
          {loading && <p className="reports-state">Carregando relatórios…</p>}
          {!loading && !error && reports.length === 0 && <div className="reports-empty"><span aria-hidden="true">✓</span><h3>Tudo em dia</h3><p>Não há relatórios aguardando aprovação.</p></div>}
          <div className="reports-cards">{reports.map((report) => <button key={report.id} className={`report-card${selected?.id === report.id ? ' is-selected' : ''}`} onClick={() => openReport(report.id)}>
            <span className="report-card-top"><span className="report-status-dot" />Aguardando aprovação<span className="report-card-date">{date(report.submitted_at)}</span></span>
            <strong>{report.task_title}</strong><span className="report-card-case">{report.case_title || 'Caso sem título'}</span>
            <span className="report-card-footer"><span>{report.investigator_name}</span><span>{report.attachments?.length ?? 0} anexos · {report.expenses?.length ?? 0} despesas</span></span>
          </button>)}</div>
        </section>

        <section className="report-detail" aria-label="Detalhes do relatório">
          {detailLoading && <p className="reports-state">Abrindo relatório…</p>}
          {!detailLoading && !selected && <div className="detail-placeholder"><span aria-hidden="true">▤</span><h2>Selecione um relatório</h2><p>O relato, os anexos e as despesas serão exibidos aqui para análise.</p></div>}
          {selected && <>
            <div className="detail-heading"><div><p className="reports-eyebrow">RELATÓRIO #{selected.id}</p><h2>{selected.task_title}</h2><p>{selected.case_title || 'Caso sem título'} · enviado em {date(selected.submitted_at)}</p></div><span className="detail-pending">Em análise</span></div>
            <div className="detail-meta"><span><small>Investigador</small><strong>{selected.investigator_name}</strong></span><span><small>Tarefa</small><strong>#{selected.task_id}</strong></span></div>
            <section className="detail-section"><h3>Relato da diligência</h3><p className="report-narrative">{selected.content}</p></section>
            <section className="detail-section"><h3>Anexos <span>{selected.attachments?.length ?? 0}</span></h3>
              {selected.attachments?.length ? <div className="report-attachments">{selected.attachments.map((attachment) => <AttachmentPreview key={attachment.id} attachment={attachment} token={token} />)}</div> : <p className="detail-muted">Nenhum anexo enviado.</p>}
            </section>
            <section className="detail-section"><h3>Despesas vinculadas <span>{selected.expenses?.length ?? 0}</span></h3>
              {selected.expenses?.length ? <div className="report-expenses">{selected.expenses.map((expense) => <div key={expense.id}><span><strong>{expense.description}</strong><small>{expense.expense_type} · {date(expense.date)}</small></span><b>{money.format(expense.amount)}</b></div>)}</div> : <p className="detail-muted">Nenhuma despesa vinculada.</p>}
            </section>
            <div className="report-actions"><button className="action-revision" onClick={() => setRevisionOpen(true)} disabled={busy}>Solicitar revisão</button><button className="action-approve" onClick={() => finishReview('approve')} disabled={busy}>{busy ? 'Processando…' : 'Aprovar relatório'}</button></div>
          </>}
        </section>
      </div>

      {revisionOpen && <div className="revision-backdrop" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && !busy && setRevisionOpen(false)}>
        <section className="revision-dialog" role="dialog" aria-modal="true" aria-labelledby="revision-title">
          <button className="revision-close" aria-label="Fechar" onClick={() => setRevisionOpen(false)} disabled={busy}>×</button>
          <p className="reports-eyebrow">DEVOLVER AO INVESTIGADOR</p><h2 id="revision-title">Solicitar revisão</h2><p>Explique o que precisa ser corrigido. O comentário será registrado junto ao relatório.</p>
          <label htmlFor="revision-comment">Comentário obrigatório</label><textarea id="revision-comment" value={comment} onChange={(event) => setComment(event.target.value)} rows="5" maxLength="2000" placeholder="Descreva os ajustes necessários…" />
          <div className="revision-dialog-actions"><button onClick={() => setRevisionOpen(false)} disabled={busy}>Cancelar</button><button className="action-revision" onClick={() => finishReview('revision', comment)} disabled={busy || !comment.trim()}>{busy ? 'Enviando…' : 'Enviar para revisão'}</button></div>
        </section>
      </div>}
    </main>
  )
}
