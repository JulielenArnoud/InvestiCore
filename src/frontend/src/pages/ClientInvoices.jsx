import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { getClientInvoice, listClientInvoices } from "../services/billingApi";
import "./BillingPages.css";

const money = (value) => new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(Number(value));
const date = (value) => new Intl.DateTimeFormat("pt-BR").format(new Date(`${value}T00:00:00`));
const statusLabels = { PENDING: "Aguardando pagamento", PAID: "Paga", CANCELLED: "Cancelada", OVERDUE: "Vencida" };

export function ClientInvoices() {
  const { token } = useAuth();
  const [invoices, setInvoices] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    listClientInvoices(token).then((data) => active && setInvoices(data)).catch((reason) => active && setError(reason.message)).finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [token]);

  async function openInvoice(invoiceId) {
    setDetailLoading(true); setError("");
    try { setSelected(await getClientInvoice(invoiceId, token)); }
    catch (reason) {
      setSelected(null);
      setInvoices((current) => current.filter((invoice) => invoice.id !== invoiceId));
      setError(`${reason.message} A lista foi atualizada.`);
    } finally { setDetailLoading(false); }
  }

  return (
    <section className="billing-page">
      <header className="billing-hero client-hero"><div><p className="billing-eyebrow">ÁREA DO CLIENTE · UC14</p><h1>Minhas faturas</h1><p>Consulte os documentos emitidos para os seus casos e confira cada lançamento.</p></div><div className="billing-hero-stat"><strong>{invoices.length}</strong><span>faturas<br />encontradas</span></div></header>
      {error && <p className="billing-alert error" role="alert">{error}</p>}
      {loading ? <p className="billing-state">Carregando suas faturas...</p> : invoices.length === 0 ? <div className="billing-empty"><span>▤</span><h2>Nenhuma fatura disponível</h2><p>Quando houver uma fatura emitida para os seus casos, ela aparecerá aqui.</p></div> : <div className="billing-client-grid">
        <section className="billing-panel"><div className="billing-panel-heading"><div><span className="billing-step">01</span><h2>Histórico de faturas</h2></div><span className="billing-muted">Acesso restrito à sua conta</span></div><div className="billing-invoice-list">{invoices.map((invoice) => <button key={invoice.id} className={`billing-invoice-card ${selected?.id === invoice.id ? "active" : ""}`} onClick={() => openInvoice(invoice.id)}><span className="invoice-card-icon">▤</span><span className="invoice-card-main"><strong>Fatura #{invoice.id}</strong><small>Caso #{invoice.case_id} · Emitida em {date(invoice.issue_date)}</small></span><span className="invoice-card-end"><strong>{money(invoice.total_value)}</strong><small className={`invoice-status status-${invoice.payment_status?.toLowerCase()}`}>{statusLabels[invoice.payment_status] ?? invoice.payment_status}</small></span></button>)}</div></section>
        <section className="billing-panel billing-invoice-detail">{detailLoading ? <p className="billing-state">Carregando detalhes...</p> : !selected ? <div className="billing-empty compact"><span>←</span><h3>Selecione uma fatura</h3><p>Abra um item para ver o detalhamento das despesas.</p></div> : <><div className="billing-detail-head"><div><p className="billing-eyebrow">DETALHAMENTO</p><h2>Fatura #{selected.id}</h2><span>Emitida em {date(selected.issue_date)} · Caso #{selected.case_id}</span></div><span className={`invoice-status status-${selected.payment_status?.toLowerCase()}`}>{statusLabels[selected.payment_status] ?? selected.payment_status}</span></div><div className="billing-expense-list">{selected.expenses?.length ? selected.expenses.map((expense) => <article key={expense.id} className="billing-expense-row"><div><strong>{expense.description}</strong><span>{date(expense.date)} · {expense.expense_type}</span></div><strong>{money(expense.amount)}</strong></article>) : <p className="billing-state">Esta fatura não possui itens detalhados.</p>}</div><div className="billing-total-card"><div><span>Total da fatura</span><strong>{money(selected.total_value)}</strong></div></div></>}</section>
      </div>}
    </section>
  );
}
