import { authFetch } from "../lib/api";

async function request(path, token, options = {}) {
  const response = await authFetch(path, token, options);
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : "Não foi possível concluir a operação de faturamento.",
    );
  }
  return response.status === 204 ? null : response.json();
}

export const listBillingCases = (token) => request("/api/v1/cases", token);
export const listCaseExpenses = (caseId, token) =>
  request(`/api/v1/expenses?case_id=${encodeURIComponent(caseId)}`, token);

export const registerExpense = (formData, token) =>
  request("/api/v1/expenses", token, { method: "POST", body: formData });

// Regras de cobrança disponíveis (padrão Strategy no backend).
export const BILLING_TYPES = [
  { value: "INTEGRAL", label: "Integral", description: "Repassa o valor original de cada despesa." },
  { value: "TAXA_ADMINISTRATIVA", label: "Taxa administrativa (+10%)", description: "Acrescenta 10% sobre cada despesa." },
  { value: "POR_TIPO", label: "Por categoria", description: "Transporte +20%, hospedagem +15%, demais categorias sem acréscimo." },
];

export const getBillingPreview = (caseId, token, billingType = "INTEGRAL") =>
  request(
    `/api/v1/billing/cases/${encodeURIComponent(caseId)}/preview?billing_type=${encodeURIComponent(billingType)}`,
    token,
  );

export const generateInvoice = (caseId, token, billingType = "INTEGRAL") =>
  request("/api/v1/invoices", token, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ case_id: Number(caseId), billing_type: billingType }),
  });

export const listClientInvoices = (token) => request("/api/v1/invoices", token);
export const getClientInvoice = (invoiceId, token) =>
  request(`/api/v1/invoices/${encodeURIComponent(invoiceId)}`, token);

export async function downloadExpenseReceipt(expenseId, token) {
  const response = await authFetch(
    `/api/v1/expenses/${encodeURIComponent(expenseId)}/receipt`,
    token,
  );
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(typeof data?.detail === "string" ? data.detail : "Comprovante indisponível.");
  }
  return response.blob();
}

export const deleteExpense = (expenseId, token) =>
  request(`/api/v1/expenses/${encodeURIComponent(expenseId)}`, token, {
    method: "DELETE",
  });

export const updateInvoiceStatus = (invoiceId, paymentStatus, token) =>
  request(`/api/v1/invoices/${encodeURIComponent(invoiceId)}/status`, token, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ payment_status: paymentStatus }),
  });

export const payInvoice = (invoiceId, token) =>
  request(`/api/v1/invoices/${encodeURIComponent(invoiceId)}/pay`, token, {
    method: "POST",
  });

export const listCaseInvoices = (caseId, token) =>
  request(`/api/v1/billing/cases/${encodeURIComponent(caseId)}/invoices`, token);

export async function downloadClientExpenseReceipt(invoiceId, expenseId, token) {
  const response = await authFetch(
    `/api/v1/invoices/${encodeURIComponent(invoiceId)}/expenses/${encodeURIComponent(expenseId)}/receipt`,
    token,
  );
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(typeof data?.detail === "string" ? data.detail : "Comprovante indisponível.");
  }
  return response.blob();
}
