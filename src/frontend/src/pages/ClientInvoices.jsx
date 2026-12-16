import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import {
  downloadClientExpenseReceipt,
  getClientInvoice,
  listClientInvoices,
  payInvoice,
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

export function ClientInvoices() {
  const { token, user } = useAuth();
  const [invoices, setInvoices] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [showPixModal, setShowPixModal] = useState(false);
  const [paying, setPaying] = useState(false);
  const [pixCopied, setPixCopied] = useState(false);

  useEffect(() => {
    let active = true;
    listClientInvoices(token)
      .then((data) => active && setInvoices(data))
      .catch((reason) => active && setError(reason.message))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [token]);

  async function openInvoice(invoiceId) {
    setDetailLoading(true);
    setError("");
    setNotice("");
    setShowPixModal(false);
    try {
      const detail = await getClientInvoice(invoiceId, token);
      setSelected(detail);
    } catch (reason) {
      setSelected(null);
      setInvoices((current) =>
        current.filter((invoice) => invoice.id !== invoiceId),
      );
      setError(`${reason.message} A lista foi atualizada.`);
    } finally {
      setDetailLoading(false);
    }
  }

  async function handleConfirmPayment() {
    if (!selected) return;
    setPaying(true);
    setError("");
    try {
      const updated = await payInvoice(selected.id, token);
      setSelected(updated);
      setInvoices((current) =>
        current.map((inv) => (inv.id === updated.id ? updated : inv)),
      );
      setNotice(
        `Pagamento da Fatura #${selected.id} confirmado com sucesso! Quitação registrada.`,
      );
      setShowPixModal(false);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setPaying(false);
    }
  }

  async function handleDownloadReceipt(expense) {
    if (!selected) return;
    setError("");
    try {
      const blob = await downloadClientExpenseReceipt(
        selected.id,
        expense.id,
        token,
      );
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = expense.receipt_filename || "comprovante";
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (reason) {
      setError(reason.message);
    }
  }

  function handleCopyPix(pixCode) {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(pixCode);
      setPixCopied(true);
      setTimeout(() => setPixCopied(false), 2500);
    }
  }

  function handlePrint() {
    window.print();
  }

  const pixCodeSimulated = selected
    ? `00020126580014br.gov.bcb.pix0136investicore-fin-${selected.id}@investicore.dev520400005303986540${Number(
        selected.total_value,
      ).toFixed(2)}5802BR5925INVESTICORE AGENCIA LTDA6009ALEGRETE62070503***6304`
    : "";

  return (
    <section className="billing-page">
      <header className="billing-hero client-hero">
        <div>
          <p className="billing-eyebrow">ÁREA DO CLIENTE · UC14</p>
          <h1>Minhas faturas</h1>
          <p>
            Consulte os documentos emitidos para os seus casos, verifique cada
            despesa consolidada e efetue o pagamento.
          </p>
        </div>
        <div className="billing-hero-stat">
          <strong>{invoices.length}</strong>
          <span>
            faturas
            <br />
            encontradas
          </span>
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
        <p className="billing-state">Carregando suas faturas...</p>
      ) : invoices.length === 0 ? (
        <div className="billing-empty">
          <span>▤</span>
          <h2>Nenhuma fatura disponível</h2>
          <p>
            Quando houver uma fatura emitida para os seus casos, ela aparecerá
            aqui.
          </p>
        </div>
      ) : (
        <div className="billing-client-grid">
          <section className="billing-panel billing-invoice-master">
            <div className="billing-panel-heading">
              <div>
                <span className="billing-step">01</span>
                <h2>Histórico de faturas</h2>
              </div>
              <span className="billing-muted">Acesso restrito à sua conta</span>
            </div>
            <div className="billing-invoice-list">
              {invoices.map((invoice) => (
                <button
                  key={invoice.id}
                  className={`billing-invoice-card ${
                    selected?.id === invoice.id ? "active" : ""
                  }`}
                  onClick={() => openInvoice(invoice.id)}
                >
                  <span className="invoice-card-icon">▤</span>
                  <span className="invoice-card-main">
                    <strong>Fatura #{invoice.id}</strong>
                    <small>
                      Caso #{invoice.case_id} · Emitida em{" "}
                      {date(invoice.issue_date)}
                    </small>
                  </span>
                  <span className="invoice-card-end">
                    <strong>{money(invoice.total_value)}</strong>
                    <small
                      className={`invoice-status status-${invoice.payment_status?.toLowerCase()}`}
                    >
                      {statusLabels[invoice.payment_status] ??
                        invoice.payment_status}
                    </small>
                  </span>
                </button>
              ))}
            </div>
          </section>

          <section className="billing-panel billing-invoice-detail">
            {detailLoading ? (
              <p className="billing-state">Carregando detalhes...</p>
            ) : !selected ? (
              <div className="billing-empty compact">
                <span>←</span>
                <h3>Selecione uma fatura</h3>
                <p>Abra um item ao lado para ver o detalhamento das despesas.</p>
              </div>
            ) : (
              <>
                {/* Cabeçalho visível apenas na impressão */}
                <div className="invoice-print-header">
                  <div className="print-header-top">
                    <div>
                      <h2>INVESTICORE INVESTIGAÇÕES CORPORATIVAS</h2>
                      <p>CNPJ: 12.345.678/0001-90 · Inscrição Estadual: Isenta</p>
                      <p>Sede Operacional · Contato: financeiro@investicore.dev</p>
                    </div>
                    <div className="print-doc-info">
                      <h3>FATURA DE SERVIÇOS</h3>
                      <p>
                        <strong>Nº {String(selected.id).padStart(6, "0")}</strong>
                      </p>
                      <p>Emissão: {date(selected.issue_date)}</p>
                    </div>
                  </div>
                  <div className="print-client-info">
                    <p>
                      <strong>Cliente:</strong> {user?.name || "Cliente Solicitante"}{" "}
                      ({user?.email})
                    </p>
                    <p>
                      <strong>Referência:</strong> Caso Investigativo #{selected.case_id}
                    </p>
                  </div>
                </div>

                <div className="billing-detail-head">
                  <div>
                    <p className="billing-eyebrow">DETALHAMENTO</p>
                    <h2>Fatura #{selected.id}</h2>
                    <span>
                      Emitida em {date(selected.issue_date)} · Caso #{selected.case_id}
                    </span>
                  </div>
                  <div className="detail-status-wrapper">
                    <span
                      className={`invoice-status status-${selected.payment_status?.toLowerCase()}`}
                    >
                      {statusLabels[selected.payment_status] ??
                        selected.payment_status}
                    </span>
                  </div>
                </div>

                <div className="billing-actions-row">
                  <button
                    type="button"
                    className="billing-btn-print"
                    onClick={handlePrint}
                    title="Imprimir ou salvar fatura em PDF"
                  >
                    🖨️ Imprimir / Salvar PDF
                  </button>

                  {selected.payment_status === "PENDING" && (
                    <button
                      type="button"
                      className="billing-btn-pay"
                      onClick={() => setShowPixModal((prev) => !prev)}
                    >
                      💳 {showPixModal ? "Fechar Pagamento" : "Pagar Fatura (PIX)"}
                    </button>
                  )}
                </div>

                {/* Seção de Pagamento PIX Interativo */}
                {selected.payment_status === "PENDING" && showPixModal && (
                  <div className="pix-checkout-box">
                    <div className="pix-checkout-header">
                      <h4>Pagar com PIX Instantâneo</h4>
                      <span>Escaneie o QR Code ou copie o código Pix</span>
                    </div>

                    <div className="pix-body">
                      <div className="pix-qr-sim">
                        <svg
                          viewBox="0 0 100 100"
                          width="110"
                          height="110"
                          className="pix-qr-svg"
                        >
                          <rect width="100" height="100" fill="#ffffff" />
                          <rect x="10" y="10" width="25" height="25" fill="#142b50" />
                          <rect x="15" y="15" width="15" height="15" fill="#ffffff" />
                          <rect x="18" y="18" width="9" height="9" fill="#142b50" />
                          <rect x="65" y="10" width="25" height="25" fill="#142b50" />
                          <rect x="70" y="15" width="15" height="15" fill="#ffffff" />
                          <rect x="73" y="18" width="9" height="9" fill="#142b50" />
                          <rect x="10" y="65" width="25" height="25" fill="#142b50" />
                          <rect x="15" y="70" width="15" height="15" fill="#ffffff" />
                          <rect x="18" y="73" width="9" height="9" fill="#142b50" />
                          <rect x="45" y="15" width="10" height="10" fill="#142b50" />
                          <rect x="40" y="40" width="20" height="20" fill="#176e61" />
                          <rect x="65" y="65" width="25" height="10" fill="#142b50" />
                          <rect x="75" y="80" width="15" height="10" fill="#142b50" />
                        </svg>
                        <span className="pix-badge">PIX BANCO CENTRAL</span>
                      </div>

                      <div className="pix-details">
                        <p>
                          Valor total a transferir:{" "}
                          <strong>{money(selected.total_value)}</strong>
                        </p>
                        <div className="pix-code-field">
                          <input
                            type="text"
                            readOnly
                            value={pixCodeSimulated}
                            className="pix-code-input"
                          />
                          <button
                            type="button"
                            className="pix-copy-btn"
                            onClick={() => handleCopyPix(pixCodeSimulated)}
                          >
                            {pixCopied ? "✓ Copiado!" : "Copiar"}
                          </button>
                        </div>
                        <p className="pix-note">
                          Ambiente de demonstração acadêmica. Ao clicar em
                          confirmar, a quitação da fatura é registrada
                          imediatamente.
                        </p>
                      </div>
                    </div>

                    <button
                      type="button"
                      className="pix-confirm-btn"
                      onClick={handleConfirmPayment}
                      disabled={paying}
                    >
                      {paying
                        ? "Processando quitação…"
                        : "✓ Confirmar Pagamento Realizado"}
                    </button>
                  </div>
                )}

                <div className="billing-expense-list print-table-container">
                  <div className="billing-table-label">
                    Itens Consolidados na Fatura
                  </div>
                  {selected.expenses?.length ? (
                    selected.expenses.map((expense) => (
                      <article key={expense.id} className="billing-expense-row">
                        <div>
                          <strong>{expense.description}</strong>
                          <span>
                            {date(expense.date)} · {expense.expense_type}
                          </span>
                          {expense.receipt_filename && (
                            <button
                              type="button"
                              className="billing-receipt-link"
                              onClick={() => handleDownloadReceipt(expense)}
                              title="Baixar comprovante de despesa anexado"
                            >
                              📎 Comprovante: {expense.receipt_filename}
                            </button>
                          )}
                        </div>
                        <div className="billing-expense-amount">
                          <strong>{money(expense.amount)}</strong>
                        </div>
                      </article>
                    ))
                  ) : (
                    <p className="billing-state">
                      Esta fatura não possui itens detalhados.
                    </p>
                  )}
                </div>

                <div className="billing-total-card">
                  <div>
                    <span>Total da fatura</span>
                    <strong>{money(selected.total_value)}</strong>
                  </div>
                </div>

                {/* Rodapé visível apenas na impressão */}
                <div className="invoice-print-footer">
                  <p>
                    Documento emitido eletronicamente pela plataforma InvestiCore.
                  </p>
                  <p>
                    Código de Autenticação Digital:{" "}
                    <code>
                      SHA256:INV-{selected.id}-{selected.case_id}-
                      {selected.payment_status}
                    </code>
                  </p>
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </section>
  );
}
