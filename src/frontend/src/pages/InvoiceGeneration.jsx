import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import {
  BILLING_TYPES,
  generateInvoice,
  getBillingPreview,
  listBillingCases,
  listCaseInvoices,
  updateInvoiceStatus,
} from "../services/billingApi";
import "./BillingPages.css";

const money = (value) =>
  new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(
    Number(value),
  );
const date = (value) =>
  new Intl.DateTimeFormat("pt-BR").format(new Date(`${value}T00:00:00`));

const statusLabels = {
  PENDING: "Aguardando pagamento",
  PAID: "Paga",
  CANCELLED: "Cancelada",
  OVERDUE: "Vencida",
};

export function InvoiceGeneration() {
  const { token } = useAuth();
  const [cases, setCases] = useState([]);
  const [caseId, setCaseId] = useState("");
  const [billingType, setBillingType] = useState(BILLING_TYPES[0].value);
  const [preview, setPreview] = useState(null);
  const [caseInvoices, setCaseInvoices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadCaseData = useCallback(
    async (selectedCaseId) => {
      if (!selectedCaseId) return;
      try {
        const [prevData, invData] = await Promise.all([
          getBillingPreview(selectedCaseId, token, billingType),
          listCaseInvoices(selectedCaseId, token).catch(() => []),
        ]);
        setPreview(prevData);
        setCaseInvoices(invData);
      } catch (reason) {
        setError(reason.message);
      }
    },
    [token, billingType],
  );

  useEffect(() => {
    let active = true;
    listBillingCases(token)
      .then((data) => {
        if (!active) return;
        setCases(data);
        if (data.length) setCaseId(String(data[0].id));
      })
      .catch((reason) => {
        if (active) setError(reason.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [token]);

  useEffect(() => {
    if (!caseId) return;
    let active = true;
    Promise.all([
      getBillingPreview(caseId, token, billingType),
      listCaseInvoices(caseId, token).catch(() => []),
    ])
      .then(([prevData, invData]) => {
        if (!active) return;
        setPreview(prevData);
        setCaseInvoices(invData);
      })
      .catch((reason) => {
        if (active) setError(reason.message);
      });
    return () => {
      active = false;
    };
  }, [caseId, billingType, token]);

  const selectedBillingType =
    BILLING_TYPES.find((item) => item.value === billingType) ?? BILLING_TYPES[0];

  async function issue() {
    if (!preview?.expenses.length || busy) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const invoice = await generateInvoice(caseId, token, billingType);
      setNotice(
        `Fatura #${invoice.id} emitida com sucesso no valor de ${money(invoice.total_value)}! ${invoice.expenses.length} despesa(s) consolidada(s).`,
      );
      await loadCaseData(caseId);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleStatusChange(invoiceId, newStatus) {
    setError("");
    setNotice("");
    setBusy(true);
    try {
      await updateInvoiceStatus(invoiceId, newStatus, token);
      setNotice(
        `Fatura #${invoiceId} atualizada para ${statusLabels[newStatus] || newStatus}.`,
      );
      await loadCaseData(caseId);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="billing-page">
      <header className="billing-hero invoice-hero">
        <div>
          <p className="billing-eyebrow">FATURAMENTO · UC04</p>
          <h1>Gerar fatura</h1>
          <p>
            Revise as despesas pendentes do caso antes de consolidar a cobrança e gerencie faturas emitidas.
          </p>
        </div>
        <div className="billing-hero-mark" aria-hidden="true">
          R$
        </div>
      </header>

      {notice && (
        <p className="billing-alert success" role="status">
          {notice}
        </p>
      )}
      {error && (
        <p className="billing-alert error" role="alert">
          {error}
        </p>
      )}

      {loading ? (
        <p className="billing-state">Carregando casos...</p>
      ) : cases.length === 0 ? (
        <div className="billing-empty">
          <h2>Nenhum caso disponível</h2>
          <p>Cadastre um caso e suas despesas para emitir uma fatura.</p>
        </div>
      ) : (
        <div className="billing-generation">
          <div className="billing-generation-main">
            <section className="billing-panel">
              <div className="billing-panel-heading">
                <div>
                  <span className="billing-step">01</span>
                  <h2>Selecionar caso</h2>
                </div>
              </div>
              <label className="billing-select-label">
                Caso para faturamento
                <select
                  value={caseId}
                  onChange={(event) => {
                    setPreview(null);
                    setError("");
                    setNotice("");
                    setCaseId(event.target.value);
                  }}
                >
                  {cases.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.title}
                    </option>
                  ))}
                </select>
              </label>

              <label className="billing-select-label billing-strategy-label">
                Regra de cobrança
                <select
                  value={billingType}
                  onChange={(event) => {
                    setError("");
                    setBillingType(event.target.value);
                  }}
                >
                  {BILLING_TYPES.map((item) => (
                    <option key={item.value} value={item.value}>
                      {item.label}
                    </option>
                  ))}
                </select>
                <small className="billing-muted">{selectedBillingType.description}</small>
              </label>

              <div className="billing-panel-heading billing-table-heading">
                <div>
                  <span className="billing-step">02</span>
                  <h2>Resumo de cobrança</h2>
                </div>
                <span className="billing-muted">
                  {preview?.expenses.length ?? 0} despesas pendentes
                </span>
              </div>

              {!preview ? (
                <p className="billing-state">Carregando resumo...</p>
              ) : preview.expenses.length === 0 ? (
                <div className="billing-empty compact">
                  <span>✓</span>
                  <h3>Nenhuma despesa pendente</h3>
                  <p>Este caso não possui lançamentos aguardando faturamento.</p>
                </div>
              ) : (
                <>
                  <div className="billing-expense-list">
                    {preview.expenses.map((expense) => (
                      <article key={expense.id} className="billing-expense-row">
                        <div>
                          <strong>{expense.description}</strong>
                          <span>
                            {date(expense.date)} · {expense.expense_type}
                          </span>
                        </div>
                        <div className="billing-expense-amount">
                          <strong>{money(expense.amount)}</strong>
                        </div>
                      </article>
                    ))}
                  </div>
                  <div className="billing-total-card">
                    <div>
                      <span>Total de despesas</span>
                      <strong>{money(preview.expense_total)}</strong>
                    </div>
                    <div>
                      <span>
                        Total a cobrar <small>({selectedBillingType.label})</small>
                      </span>
                      <strong>{money(preview.billing_total ?? preview.expense_total)}</strong>
                    </div>
                    <div>
                      <span>
                        Horas registradas{" "}
                        <small>(informativo operacional, não cobradas)</small>
                      </span>
                      <strong>
                        {Number(preview.informational_hours).toLocaleString("pt-BR")}{" "}
                        h
                      </strong>
                    </div>
                  </div>
                  <button
                    className="billing-primary"
                    type="button"
                    onClick={issue}
                    disabled={busy}
                  >
                    {busy ? "Emitindo fatura…" : "Emitir fatura e consolidar despesas"}
                  </button>
                </>
              )}
            </section>

            {caseInvoices.length > 0 && (
              <section className="billing-panel" style={{ marginTop: "1.2rem" }}>
                <div className="billing-panel-heading">
                  <div>
                    <span className="billing-step">03</span>
                    <h2>Faturas emitidas para este caso</h2>
                  </div>
                  <span className="billing-muted">
                    {caseInvoices.length} fatura(s)
                  </span>
                </div>
                <div className="billing-invoice-list">
                  {caseInvoices.map((inv) => (
                    <article key={inv.id} className="billing-invoice-card" style={{ cursor: "default" }}>
                      <span className="invoice-card-icon">▤</span>
                      <div className="invoice-card-main">
                        <strong>Fatura #{inv.id}</strong>
                        <small>
                          Emitida em {date(inv.issue_date)} · {inv.expenses?.length || 0} item(ns)
                        </small>
                      </div>
                      <div className="invoice-card-end">
                        <strong>{money(inv.total_value)}</strong>
                        <span className={`invoice-status status-${inv.payment_status?.toLowerCase()}`}>
                          {statusLabels[inv.payment_status] ?? inv.payment_status}
                        </span>
                        {inv.payment_status === "PENDING" && (
                          <div className="billing-analyst-actions">
                            <button
                              type="button"
                              className="billing-action-btn action-pay"
                              onClick={() => handleStatusChange(inv.id, "PAID")}
                              disabled={busy}
                              title="Confirmar quitação financeira manual"
                            >
                              ✓ Baixar (Paga)
                            </button>
                            <button
                              type="button"
                              className="billing-action-btn action-cancel"
                              onClick={() => handleStatusChange(inv.id, "CANCELLED")}
                              disabled={busy}
                              title="Cancelar fatura e liberar despesas"
                            >
                              ✕ Cancelar
                            </button>
                          </div>
                        )}
                      </div>
                    </article>
                  ))}
                </div>
              </section>
            )}
          </div>

          <aside className="billing-note">
            <span aria-hidden="true">i</span>
            <div>
              <strong>Regras de Faturamento (UC04)</strong>
              <p>
                A emissão consolida unicamente as despesas pendentes do caso.
                Ao emitir, a fatura é disponibilizada imediatamente no portal do cliente para consulta e quitação.
              </p>
            </div>
          </aside>
        </div>
      )}
    </section>
  );
}
