import { useState } from 'react'
import {
  InvestigationRequestApiError,
  createInvestigationRequest,
} from '../services/investigationRequestsApi'
import './InvestigationRequestForm.css'

const MAX_CASE_DESCRIPTION_LENGTH = 5000
const MAX_CLIENT_NAME_LENGTH = 200

// Valida os campos no front antes de chamar a API, espelhando as
// regras da entidade InvestigationRequest do backend (RF09 / UC09).
function validate({ caseDescription, clientName, consent }) {
  const errors = {}

  const trimmedDescription = caseDescription.trim()
  if (!trimmedDescription) {
    errors.caseDescription = 'Conte pelo menos um pouco sobre o caso.'
  } else if (!/\p{L}/u.test(trimmedDescription)) {
    errors.caseDescription = 'A descrição do caso deve conter texto, não apenas números.'
  } else if (trimmedDescription.length > MAX_CASE_DESCRIPTION_LENGTH) {
    errors.caseDescription = `A descrição deve ter no máximo ${MAX_CASE_DESCRIPTION_LENGTH} caracteres.`
  }

  if (clientName.trim().length > MAX_CLIENT_NAME_LENGTH) {
    errors.clientName = `O nome deve ter no máximo ${MAX_CLIENT_NAME_LENGTH} caracteres.`
  }

  if (!consent) {
    errors.consent = 'É necessário autorizar o tratamento dos dados para enviar a solicitação.'
  }

  return errors
}

function InvestigationRequestForm() {
  const [caseDescription, setCaseDescription] = useState('')
  const [clientName, setClientName] = useState('')
  const [consent, setConsent] = useState(false)
  const [fieldErrors, setFieldErrors] = useState({})
  const [status, setStatus] = useState('idle') // idle | submitting | success | error
  const [submitError, setSubmitError] = useState('')
  const [confirmedRequest, setConfirmedRequest] = useState(null)

  const handleSubmit = async (event) => {
    event.preventDefault()

    const errors = validate({ caseDescription, clientName, consent })
    setFieldErrors(errors)
    if (Object.keys(errors).length > 0) {
      return
    }

    setStatus('submitting')
    setSubmitError('')

    try {
      const created = await createInvestigationRequest({
        caseDescription: caseDescription.trim(),
        clientName: clientName.trim(),
        consentGiven: consent,
      })
      setConfirmedRequest(created)
      setStatus('success')
      setCaseDescription('')
      setClientName('')
      setConsent(false)
    } catch (error) {
      const message =
        error instanceof InvestigationRequestApiError
          ? error.message
          : 'Não foi possível registrar a solicitação. Tente novamente.'
      setSubmitError(message)
      setStatus('error')
    }
  }

  const handleNewRequest = () => {
    setStatus('idle')
    setConfirmedRequest(null)
  }

  if (status === 'success' && confirmedRequest) {
    return (
      <div className="investigation-request-confirmation" role="status">
        <h2>Solicitação enviada</h2>
        <p>
          Recebemos sua solicitação e ela já está disponível para nossa equipe
          analisar.
        </p>
        <dl>
          <dt>Protocolo</dt>
          <dd>{confirmedRequest.id}</dd>
          <dt>Status</dt>
          <dd>Pendente de análise</dd>
        </dl>
        <button type="button" className="investigation-request-secondary-button" onClick={handleNewRequest}>
          Enviar outra solicitação
        </button>
      </div>
    )
  }

  return (
    <form className="investigation-request-form" onSubmit={handleSubmit} noValidate>
      <h2>Solicitar investigação</h2>
      <p className="investigation-request-intro">
        Conte pra gente as informações iniciais do caso. Se preferir, você
        pode enviar a solicitação sem se identificar.
      </p>

      <div className="investigation-request-field">
        <label htmlFor="case-description">Descrição do caso</label>
        <textarea
          id="case-description"
          name="case-description"
          rows={6}
          value={caseDescription}
          onChange={(event) => setCaseDescription(event.target.value)}
          aria-invalid={Boolean(fieldErrors.caseDescription)}
          aria-describedby={fieldErrors.caseDescription ? 'case-description-error' : undefined}
        />
        {fieldErrors.caseDescription && (
          <span id="case-description-error" className="investigation-request-field-error">
            {fieldErrors.caseDescription}
          </span>
        )}
      </div>

      <div className="investigation-request-field">
        <label htmlFor="client-name">Seu nome (opcional)</label>
        <input
          id="client-name"
          name="client-name"
          type="text"
          value={clientName}
          onChange={(event) => setClientName(event.target.value)}
          aria-invalid={Boolean(fieldErrors.clientName)}
          aria-describedby={fieldErrors.clientName ? 'client-name-error' : undefined}
        />
        {fieldErrors.clientName && (
          <span id="client-name-error" className="investigation-request-field-error">
            {fieldErrors.clientName}
          </span>
        )}
      </div>

      <div className="investigation-request-consent">
        <input
          id="consent"
          name="consent"
          type="checkbox"
          checked={consent}
          onChange={(event) => setConsent(event.target.checked)}
          aria-invalid={Boolean(fieldErrors.consent)}
          aria-describedby={fieldErrors.consent ? 'consent-error' : undefined}
        />
        <label htmlFor="consent">
          Autorizo o tratamento dos dados informados nesta solicitação pela
          agência, exclusivamente para analisá-la e dar andamento à
          investigação, conforme a LGPD.
        </label>
      </div>
      {fieldErrors.consent && (
        <span id="consent-error" className="investigation-request-field-error investigation-request-consent-error">
          {fieldErrors.consent}
        </span>
      )}

      {status === 'error' && (
        <div className="investigation-request-banner-error" role="alert">
          {submitError}
        </div>
      )}

      <button type="submit" className="investigation-request-submit" disabled={status === 'submitting'}>
        {status === 'submitting' ? 'Enviando...' : 'Enviar solicitação'}
      </button>
    </form>
  )
}

export default InvestigationRequestForm