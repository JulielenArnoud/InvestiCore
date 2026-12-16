import { useCallback, useEffect, useMemo, useState } from "react";
import { useAuth } from "../context/AuthContext";
import {
  decideInvestigationRequest,
  listInvestigationRequests,
} from "../services/investigationRequestsApi";
import "./TriagemSolicitacoes.css";

const STATUS_LABELS = {
  pending: "Pendente",
  under_review: "Em análise",
  accepted: "Aceita",
  rejected: "Recusada",
};

const FILTERS = [
  { value: "all", label: "Todas" },
  { value: "pending", label: "Pendentes" },
  { value: "accepted", label: "Aceitas" },
  { value: "rejected", label: "Recusadas" },
];

// O backend salva em UTC. Se a data vier sem fuso, tratamos como UTC
// e exibimos no horário de Brasília.
function formatDate(value) {
  if (!value) return "";
  const hasTimezone = /(Z|[+-]\d{2}:?\d{2})$/.test(value);
  const date = new Date(hasTimezone ? value : `${value}Z`);
  return new Intl.DateTimeFormat("pt-BR", {
    timeZone: "America/Sao_Paulo",
    dateStyle: "short",
    timeStyle: "short",
  }).format(date);
}

export function TriagemSolicitacoes() {
  const { token } = useAuth();
  const [requests, setRequests] = useState([]);
  const [filter, setFilter] = useState("pending");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [savingId, setSavingId] = useState(null);
  const [rejectingId, setRejectingId] = useState(null);
  const [reason, setReason] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setRequests(await listInvestigationRequests(token));
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, [token]);

    useEffect(() => {
    let ignore = false;

    async function carregarInicial() {
      try {
        const dados = await listInvestigationRequests(token);
        if (!ignore) setRequests(dados);
      } catch (loadError) {
        if (!ignore) setError(loadError.message);
      } finally {
        if (!ignore) setLoading(false);
      }
    }

    carregarInicial();
    return () => {
      ignore = true;
    };
  }, [token]);

  const counts = useMemo(() => {
    const result = { all: requests.length, pending: 0, accepted: 0, rejected: 0 };
    requests.forEach((item) => {
      if (item.status === "pending") result.pending += 1;
      if (item.status === "accepted") result.accepted += 1;
      if (item.status === "rejected") result.rejected += 1;
    });
    return result;
  }, [requests]);

  const visible = useMemo(() => {
    const list =
      filter === "all"
        ? requests
        : requests.filter((item) => item.status === filter);
    return [...list].sort(
      (a, b) => new Date(b.created_at) - new Date(a.created_at),
    );
  }, [requests, filter]);

  async function handleDecision(request, decision, reasonText) {
    setSavingId(request.id);
    setActionError("");
    try {
      const updated = await decideInvestigationRequest(
        token,
        request.id,
        decision,
        reasonText,
      );
      setRequests((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
      setRejectingId(null);
      setReason("");
    } catch (decisionError) {
      setActionError(decisionError.message);
    } finally {
      setSavingId(null);
    }
  }

  return (
    <section className="triage-page">
      <header className="triage-header">
        <div>
          <p className="triage-eyebrow">INVESTICORE · TRIAGEM</p>
          <h1 className="triage-title">Solicitações de investigação</h1>
          <p className="triage-subtitle">
            Analise as solicitações recebidas e decida se serão aceitas ou
            recusadas.
          </p>
        </div>
        <button type="button" className="triage-refresh" onClick={load}>
          Atualizar lista
        </button>
      </header>

      <div className="triage-filters" role="group" aria-label="Filtrar por status">
        {FILTERS.map((item) => (
          <button
            key={item.value}
            type="button"
            className={
              filter === item.value
                ? "triage-filter triage-filter--active"
                : "triage-filter"
            }
            onClick={() => setFilter(item.value)}
          >
            {item.label} ({counts[item.value]})
          </button>
        ))}
      </div>

      {actionError && (
        <p className="triage-error" role="alert">
          {actionError}
        </p>
      )}
      {loading && <p className="triage-state">Carregando solicitações...</p>}
      {error && (
        <p className="triage-error" role="alert">
          {error}
        </p>
      )}
      {!loading && !error && visible.length === 0 && (
        <div className="triage-empty">
          <h2>Nenhuma solicitação para exibir</h2>
          <p>Quando houver solicitações com este status, elas aparecerão aqui.</p>
        </div>
      )}

      <div className="triage-list">
        {visible.map((item) => {
          const isPending = item.status === "pending";
          const isRejecting = rejectingId === item.id;
          const isSaving = savingId === item.id;

          return (
            <article className="triage-card" key={item.id}>
              <div className="triage-card-top">
                <span className={`triage-badge triage-badge--${item.status}`}>
                  {STATUS_LABELS[item.status] ?? item.status}
                </span>
                <span className="triage-date">{formatDate(item.created_at)}</span>
              </div>

              <p className="triage-client">
                Cliente: <strong>{item.client_name || "Anônimo"}</strong>
              </p>
              <p className="triage-description">{item.case_description}</p>

              {item.status === "rejected" && item.rejection_reason && (
                <p className="triage-reason">Motivo: {item.rejection_reason}</p>
              )}
              {item.decided_at && (
                <p className="triage-date">
                  Decidida em {formatDate(item.decided_at)}
                </p>
              )}

              {isPending && !isRejecting && (
                <div className="triage-actions">
                  <button
                    type="button"
                    className="triage-accept"
                    disabled={isSaving}
                    onClick={() => handleDecision(item, "accepted")}
                  >
                    {isSaving ? "Salvando..." : "Aceitar"}
                  </button>
                  <button
                    type="button"
                    className="triage-reject"
                    disabled={isSaving}
                    onClick={() => {
                      setRejectingId(item.id);
                      setReason("");
                      setActionError("");
                    }}
                  >
                    Recusar
                  </button>
                </div>
              )}

              {isPending && isRejecting && (
                <div className="triage-reject-form">
                  <label htmlFor={`reason-${item.id}`}>
                    Motivo da recusa (opcional)
                  </label>
                  <textarea
                    id={`reason-${item.id}`}
                    value={reason}
                    maxLength={500}
                    onChange={(event) => setReason(event.target.value)}
                  />
                  <div className="triage-actions">
                    <button
                      type="button"
                      className="triage-reject"
                      disabled={isSaving}
                      onClick={() => handleDecision(item, "rejected", reason)}
                    >
                      {isSaving ? "Salvando..." : "Confirmar recusa"}
                    </button>
                    <button
                      type="button"
                      className="triage-cancel"
                      disabled={isSaving}
                      onClick={() => setRejectingId(null)}
                    >
                      Cancelar
                    </button>
                  </div>
                </div>
              )}
            </article>
          );
        })}
      </div>
    </section>
  );
}