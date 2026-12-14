import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ExpenseRegistration } from "./ExpenseRegistration";
import { InvoiceGeneration } from "./InvoiceGeneration";
import { ClientInvoices } from "./ClientInvoices";
import {
  generateInvoice,
  getBillingPreview,
  getClientInvoice,
  listBillingCases,
  listCaseExpenses,
  listCaseInvoices,
  listClientInvoices,
  registerExpense,
} from "../services/billingApi";

vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ token: "session-token" }) }));
vi.mock("../services/billingApi", () => ({
  BILLING_TYPES: [
    { value: "INTEGRAL", label: "Integral", description: "Repassa o valor original de cada despesa." },
    { value: "TAXA_ADMINISTRATIVA", label: "Taxa administrativa (+10%)", description: "Acrescenta 10% sobre cada despesa." },
    { value: "POR_TIPO", label: "Por categoria", description: "Transporte +20%, hospedagem +15%." },
  ],
  generateInvoice: vi.fn(),
  getBillingPreview: vi.fn(),
  getClientInvoice: vi.fn(),
  listBillingCases: vi.fn(),
  listCaseExpenses: vi.fn(),
  listClientInvoices: vi.fn(),
  registerExpense: vi.fn(),
  listCaseInvoices: vi.fn().mockResolvedValue([]),
  updateInvoiceStatus: vi.fn(),
  deleteExpense: vi.fn(),
  downloadExpenseReceipt: vi.fn(),
  downloadClientExpenseReceipt: vi.fn(),
  payInvoice: vi.fn(),
}));

const pendingPreview = {
  case_id: 5,
  expenses: [{ id: 1, description: "Deslocamento", amount: "20.00", date: "2026-09-01", expense_type: "TRANSPORTE" }],
  expense_total: "20.00",
  informational_hours: "3.50",
  billing_type: "INTEGRAL",
  billing_total: "20.00",
};

beforeEach(() => {
  vi.clearAllMocks();
  listBillingCases.mockResolvedValue([{ id: 5, title: "Caso Aurora" }]);
  listCaseExpenses.mockResolvedValue([]);
  listCaseInvoices.mockResolvedValue([]);
  getBillingPreview.mockResolvedValue(pendingPreview);
  registerExpense.mockResolvedValue({ id: 9 });
});

afterEach(() => cleanup());

describe("billing pages", () => {
  it("refreshes the case expenses after successful registration without reload", async () => {
    const user = userEvent.setup();
    render(<ExpenseRegistration />);
    await screen.findByRole("option", { name: "Caso Aurora" });
    await user.type(screen.getByLabelText("Descrição *"), "Táxi para diligência");
    await user.clear(screen.getByLabelText("Valor (R$) *"));
    await user.type(screen.getByLabelText("Valor (R$) *"), "18.75");
    await user.click(screen.getByRole("button", { name: "Registrar despesa" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Despesa registrada");
    expect(registerExpense).toHaveBeenCalledWith(expect.any(FormData), "session-token");
    await waitFor(() => expect(listCaseExpenses).toHaveBeenCalledTimes(2));
  });

  it("shows invoice hours separately from the amount charged and refreshes after issue", async () => {
    const user = userEvent.setup();
    generateInvoice.mockResolvedValue({ id: 16, expenses: [{ id: 1 }] });
    getBillingPreview.mockResolvedValueOnce(pendingPreview).mockResolvedValueOnce({ ...pendingPreview, expenses: [] });
    render(<InvoiceGeneration />);
    await screen.findByText("Deslocamento");
    expect(screen.getAllByText((_, element) => element.tagName === "STRONG" && element.textContent.includes("20,00")).length).toBeGreaterThan(0);
    expect(screen.getByText(/3,5 h/)).toBeInTheDocument();
    expect(screen.getByText(/não cobradas/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Emitir fatura/ }));
    expect(await screen.findByRole("status")).toHaveTextContent("Fatura #16 emitida");
    await waitFor(() => expect(getBillingPreview).toHaveBeenCalledTimes(2));
  });

  it("recalculates the preview and issues the invoice with the selected billing rule", async () => {
    const user = userEvent.setup();
    generateInvoice.mockResolvedValue({ id: 17, total_value: "22.00", expenses: [{ id: 1 }] });
    getBillingPreview.mockImplementation((_caseId, _token, billingType) =>
      Promise.resolve(
        billingType === "TAXA_ADMINISTRATIVA"
          ? { ...pendingPreview, billing_type: billingType, billing_total: "22.00" }
          : pendingPreview,
      ),
    );
    render(<InvoiceGeneration />);
    await screen.findByText("Deslocamento");
    await user.selectOptions(screen.getByLabelText(/Regra de cobrança/), "TAXA_ADMINISTRATIVA");
    await waitFor(() => expect(getBillingPreview).toHaveBeenLastCalledWith("5", "session-token", "TAXA_ADMINISTRATIVA"));
    expect(await screen.findByText(/22,00/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Emitir fatura/ }));
    expect(generateInvoice).toHaveBeenCalledWith("5", "session-token", "TAXA_ADMINISTRATIVA");
    expect(await screen.findByRole("status")).toHaveTextContent("Fatura #17 emitida");
  });

  it("shows a real empty state when the authenticated client has no invoices", async () => {
    listClientInvoices.mockResolvedValue([]);
    render(<ClientInvoices />);
    expect(await screen.findByText("Nenhuma fatura disponível")).toBeInTheDocument();
    expect(listClientInvoices).toHaveBeenCalledWith("session-token");
  });

  it("opens the invoice detail returned for the authenticated client", async () => {
    const user = userEvent.setup();
    listClientInvoices.mockResolvedValue([{ id: 12, case_id: 5, total_value: "20.00", issue_date: "2026-09-01", payment_status: "PENDING" }]);
    getClientInvoice.mockResolvedValue({ id: 12, case_id: 5, total_value: "20.00", issue_date: "2026-09-01", payment_status: "PENDING", expenses: [{ id: 1, description: "Deslocamento", amount: "20.00", date: "2026-09-01", expense_type: "TRANSPORTE" }] });
    render(<ClientInvoices />);
    await user.click(await screen.findByRole("button", { name: /Fatura #12/ }));
    expect(await screen.findByText("Deslocamento")).toBeInTheDocument();
    expect(getClientInvoice).toHaveBeenCalledWith(12, "session-token");
  });

  it("blocks a zero expense at the browser form", async () => {
    listCaseExpenses.mockResolvedValue([]);
    render(<ExpenseRegistration />);
    await screen.findByLabelText("Valor (R$) *");
    const amount = screen.getByLabelText("Valor (R$) *");
    expect(amount).toHaveAttribute("min", "0.01");
    expect(amount.closest("form").checkValidity()).toBe(false);
    expect(registerExpense).not.toHaveBeenCalled();
  });
});
