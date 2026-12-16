import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import {
  deleteExpense,
  downloadExpenseReceipt,
  listBillingCases,
  listCaseExpenses,
  registerExpense,
} from "../services/billingApi";
import "./BillingPages.css";

const today = () => new Date().toISOString().slice(0, 10);
const money = (value) =>
  new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(
    Number(value),
  );
const date = (value) =>
  new Intl.DateTimeFormat("pt-BR").format(new Date(`${value}T00:00:00`));

export function ExpenseRegistration() {
  const { token } = useAuth();
  const [cases, setCases] = useState([]);
  const [caseId, setCaseId] = useState("");
  const [expenses, setExpenses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const refreshExpenses = useCallback(
    async (selectedCase) => {
      if (!selectedCase) {
        setExpenses([]);
        return;
      }
      try {
        const data = await listCaseExpenses(selectedCase, token);
        setExpenses(data);
      } catch (reason) {
        setError(reason.message);
      }
    },
    [token],
  );

  useEffect(() => {
    let active = true;
    listBillingCases(token)
      .then((data) => {
        if (!active) return;
        setCases(data);
        if (data.length) setCaseId(String(data[0].id));
      })
      .catch((reason) => active && setError(reason.message))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [token]);

  useEffect(() => {
    if (!caseId) return;
    let active = true;
    listCaseExpenses(caseId, token)
      .then((data) => active && setExpenses(data))
      .catch((reason) => active && setError(reason.message));
    return () => {
      active = false;
    };
  }, [caseId, token]);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    setBusy(true);
    const form = event.currentTarget;
    const formData = new FormData(form);
    formData.set("case_id", caseId);
    if (!form.elements.receipt.files.length) formData.delete("receipt");
    try {
      await registerExpense(formData, token);
      form.reset();
      await refreshExpenses(caseId);
      setNotice("Despesa registrada e adicionada ao caso com sucesso.");
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete(expenseId) {
    if (!window.confirm("Deseja realmente excluir este lançamento de despesa?")) {
      return;
    }
    setError("");
    setNotice("");
    setBusy(true);
    try {
      await deleteExpense(expenseId, token);
      setNotice("Lançamento de despesa excluído com sucesso.");
      await refreshExpenses(caseId);
    } catch (reason) {
      setError(reason.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleDownloadReceipt(expense) {
    setError("");
    try {
      const blob = await downloadExpenseReceipt(expense.id, token);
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

  return (
    <section className="billing-page">
      <header className="billing-hero">
        <div>
          <p className="billing-eyebrow">GESTÃO FINANCEIRA · UC07</p>
          <h1>Registrar despesas</h1>
          <p>
            Registre custos reais vinculados a um caso e acompanhe os lançamentos antes do faturamento.
          </p>
        </div>
        <div className="billing-hero-stat">
          <strong>{expenses.length}</strong>
          <span>
            lançamentos
            <br />
            neste caso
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
        <p className="billing-state">Carregando casos...</p>
      ) : cases.length === 0 ? (
        <div className="billing-empty">
          <h2>Nenhum caso disponível</h2>
          <p>Não há casos cadastrados para associar uma despesa.</p>
        </div>
      ) : (
        <div className="billing-columns">
          <section className="billing-panel">
            <div className="billing-panel-heading">
              <div>
                <span className="billing-step">01</span>
                <h2>Novo lançamento</h2>
              </div>
              <p>Os campos marcados com * são obrigatórios.</p>
            </div>
            <form className="billing-form" onSubmit={submit}>
              <label>
                Caso *
                <select
                  value={caseId}
                  onChange={(event) => setCaseId(event.target.value)}
                  required
                >
                  {cases.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.title}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Descrição *
                <input
                  name="description"
                  maxLength="255"
                  placeholder="Ex.: deslocamento para diligência"
                  required
                />
              </label>
              <div className="billing-form-row">
                <label>
                  Valor (R$) *
                  <input
                    name="amount"
                    type="number"
                    min="0.01"
                    step="0.01"
                    placeholder="0,00"
                    required
                  />
                </label>
                <label>
                  Data da despesa *
                  <input
                    name="expense_date"
                    type="date"
                    defaultValue={today()}
                    required
                  />
                </label>
              </div>
              <div className="billing-form-row">
                <label>
                  Categoria *
                  <select name="expense_type" defaultValue="TRANSPORTE">
                    <option value="TRANSPORTE">Transporte</option>
                    <option value="HOSPEDAGEM">Hospedagem</option>
                    <option value="ALIMENTACAO">Alimentação</option>
                    <option value="CARTORIO">Cartório / taxas</option>
                    <option value="OUTROS">Outros</option>
                  </select>
                </label>
                <label>
                  Comprovante
                  <input
                    name="receipt"
                    type="file"
                    accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
                  />
                </label>
              </div>
              <p className="billing-hint">
                Comprovante opcional · PDF, JPG ou PNG · até 25 MB.
              </p>
              <button
                className="billing-primary"
                type="submit"
                disabled={busy || !caseId}
              >
                {busy ? "Salvando…" : "Registrar despesa"}
              </button>
            </form>
          </section>

          <section className="billing-panel">
            <div className="billing-panel-heading">
              <div>
                <span className="billing-step">02</span>
                <h2>Despesas do caso</h2>
              </div>
              <span className="billing-muted">
                {cases.find((item) => String(item.id) === caseId)?.title}
              </span>
            </div>

            {expenses.length === 0 ? (
              <div className="billing-empty compact">
                <span>＋</span>
                <h3>Ainda sem lançamentos</h3>
                <p>Despesas registradas para este caso aparecerão aqui.</p>
              </div>
            ) : (
              <div className="billing-expense-list">
                {expenses.map((expense) => (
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
                          title="Clique para baixar o comprovante"
                        >
                          📎 {expense.receipt_filename}
                        </button>
                      )}
                    </div>
                    <div className="billing-expense-amount">
                      <strong>{money(expense.amount)}</strong>
                      <div className="billing-expense-actions">
                        <span
                          className={`expense-status ${
                            expense.invoice_id ? "status-billed" : "status-pending"
                          }`}
                        >
                          {expense.invoice_id ? "Faturada" : "Pendente"}
                        </span>
                        {!expense.invoice_id && (
                          <button
                            type="button"
                            className="billing-delete-btn"
                            onClick={() => handleDelete(expense.id)}
                            disabled={busy}
                            title="Excluir este lançamento"
                          >
                            Excluir
                          </button>
                        )}
                      </div>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </section>
  );
}
