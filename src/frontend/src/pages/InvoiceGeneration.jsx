import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { BILLING_TYPES, generateInvoice, getBillingPreview, listBillingCases } from "../services/billingApi";
import "./BillingPages.css";

const money = (value) => new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(Number(value));
const date = (value) => new Intl.DateTimeFormat("pt-BR").format(new Date(`${value}T00:00:00`));

export function InvoiceGeneration() {
  const { token } = useAuth();
  const [cases, setCases] = useState([]);
  const [caseId, setCaseId] = useState("");
  const [billingType, setBillingType] = useState(BILLING_TYPES[0].value);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    let active = true;
    listBillingCases(token).then((data) => {
      if (!active) return;
      setCases(data);
      if (data.length) setCaseId(String(data[0].id));
    }).catch((reason) => setError(reason.message)).finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [token]);

  useEffect(() => {
    if (!caseId) return;
    let active = true;
    getBillingPreview(caseId, token, billingType).then((data) => active && setPreview(data)).catch((reason) => active && setError(reason.message));
    return () => { active = false; };
  }, [caseId, billingType, token]);

  const selectedBillingType = BILLING_TYPES.find((item) => item.value === billingType) ?? BILLING_TYPES[0];

  async function issue() {
    if (!preview?.expenses.length || busy) return;
    setBusy(true); setError(""); setNotice("");
    try {
      const invoice = await generateInvoice(caseId, token, billingType);
      setNotice(`Fatura #${invoice.id} emitida com sucesso no valor de ${money(invoice.total_value)}. ${invoice.expenses.length} despesa(s) consolidada(s).`);
      setPreview(await getBillingPreview(caseId, token, billingType));
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  return (
    <section className="billing-page">
      <header className="billing-hero invoice-hero"><div><p className="billing-eyebrow">FATURAMENTO · UC04</p><h1>Gerar fatura</h1><p>Revise as despesas pendentes do caso antes de consolidar a cobrança.</p></div><div className="billing-hero-mark" aria-hidden="true">R$</div></header>
      {notice && <p className="billing-alert success" role="status">{notice}</p>}{error && <p className="billing-alert error" role="alert">{error}</p>}
      {loading ? <p className="billing-state">Carregando casos...</p> : cases.length === 0 ? <div className="billing-empty"><h2>Nenhum caso disponível</h2><p>Cadastre um caso e suas despesas para emitir uma fatura.</p></div> : <div className="billing-generation">
        <section className="billing-panel"><div className="billing-panel-heading"><div><span className="billing-step">01</span><h2>Selecionar caso</h2></div></div><label className="billing-select-label">Caso para faturamento<select value={caseId} onChange={(event) => { setPreview(null); setError(""); setCaseId(event.target.value); }}>{cases.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}</select></label>
          <label className="billing-select-label billing-strategy-label">Regra de cobrança<select value={billingType} onChange={(event) => { setError(""); setBillingType(event.target.value); }}>{BILLING_TYPES.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}</select><small className="billing-muted">{selectedBillingType.description}</small></label>
          <div className="billing-panel-heading billing-table-heading"><div><span className="billing-step">02</span><h2>Resumo de cobrança</h2></div><span className="billing-muted">{preview?.expenses.length ?? 0} despesas pendentes</span></div>
          {!preview ? <p className="billing-state">Carregando resumo...</p> : preview.expenses.length === 0 ? <div className="billing-empty compact"><span>✓</span><h3>Nenhuma despesa pendente</h3><p>Este caso não possui lançamentos aguardando faturamento.</p></div> : <>
            <div className="billing-expense-list">{preview.expenses.map((expense) => <article key={expense.id} className="billing-expense-row"><div><strong>{expense.description}</strong><span>{date(expense.date)} · {expense.expense_type}</span></div><div className="billing-expense-amount"><strong>{money(expense.amount)}</strong></div></article>)}</div>
            <div className="billing-total-card"><div><span>Total de despesas</span><strong>{money(preview.expense_total)}</strong></div><div><span>Total a cobrar <small>({selectedBillingType.label})</small></span><strong>{money(preview.billing_total ?? preview.expense_total)}</strong></div><div><span>Horas registradas <small>(informativo, não cobradas)</small></span><strong>{Number(preview.informational_hours).toLocaleString("pt-BR")} h</strong></div></div>
            <button className="billing-primary" type="button" onClick={issue} disabled={busy}>{busy ? "Emitindo fatura…" : "Emitir fatura e consolidar despesas"}</button>
          </>}
        </section>
        <aside className="billing-note"><span aria-hidden="true">i</span><div><strong>Antes de emitir</strong><p>A fatura incluirá somente as despesas pendentes listadas acima. As horas aparecem para consulta e não alteram o valor cobrado.</p></div></aside>
      </div>}
    </section>
  );
}
