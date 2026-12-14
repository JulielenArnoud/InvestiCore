import { afterEach, describe, expect, it, vi } from "vitest";
import {
  downloadExpenseReceipt,
  generateInvoice,
  getBillingPreview,
  getClientInvoice,
  listClientInvoices,
  listBillingCases,
  listCaseExpenses,
  registerExpense,
} from "./billingApi";

afterEach(() => vi.unstubAllGlobals());

describe("billingApi", () => {
  it("registers expenses with auth and multipart without forcing JSON", async () => {
    const fetch = vi.fn().mockResolvedValue(new Response("{}", { status: 201 }));
    vi.stubGlobal("fetch", fetch);
    const form = new FormData();
    form.set("description", "Deslocamento");
    await registerExpense(form, "token");
    expect(fetch.mock.calls[0][0]).toContain("/api/v1/expenses");
    expect(fetch.mock.calls[0][1].headers.Authorization).toBe("Bearer token");
    expect(fetch.mock.calls[0][1].headers["Content-Type"]).toBeUndefined();
  });

  it("uses the selected case for previews and invoice generation", async () => {
    const fetch = vi.fn().mockImplementation(() => Promise.resolve(new Response("{}", { status: 200 })));
    vi.stubGlobal("fetch", fetch);
    await getBillingPreview(15, "token");
    expect(fetch.mock.calls[0][0]).toContain("/billing/cases/15/preview?billing_type=INTEGRAL");
    await generateInvoice(15, "token");
    expect(JSON.parse(fetch.mock.calls[1][1].body)).toEqual({ case_id: 15, billing_type: "INTEGRAL" });
  });

  it("sends the selected billing strategy to preview and invoice generation", async () => {
    const fetch = vi.fn().mockImplementation(() => Promise.resolve(new Response("{}", { status: 200 })));
    vi.stubGlobal("fetch", fetch);
    await getBillingPreview(15, "token", "POR_TIPO");
    expect(fetch.mock.calls[0][0]).toContain("billing_type=POR_TIPO");
    await generateInvoice(15, "token", "TAXA_ADMINISTRATIVA");
    expect(JSON.parse(fetch.mock.calls[1][1].body)).toEqual({ case_id: 15, billing_type: "TAXA_ADMINISTRATIVA" });
  });

  it("does not send a client id when consulting invoices", async () => {
    const fetch = vi.fn().mockImplementation(() => Promise.resolve(new Response("[]", { status: 200 })));
    vi.stubGlobal("fetch", fetch);
    await listClientInvoices("token");
    await getClientInvoice(12, "token");
    expect(fetch.mock.calls.map(([url]) => url).join(" ")).not.toContain("client_id");
  });

  it("parses API detail errors and returns receipt blobs", async () => {
    const fetch = vi
      .fn()
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "Valor inválido" }), { status: 422 }))
      .mockResolvedValueOnce(new Response("pdf", { status: 200 }));
    vi.stubGlobal("fetch", fetch);
    await expect(listBillingCases("token")).rejects.toThrow("Valor inválido");
    const blob = await downloadExpenseReceipt(4, "token");
    // Compara o conteúdo do arquivo, e não a classe Blob, que muda entre ambientes de teste.
    expect(await blob.text()).toBe("pdf");
  });

  it("lists the selected case's expenses", async () => {
    const fetch = vi.fn().mockImplementation(() => Promise.resolve(new Response("[]", { status: 200 })));
    vi.stubGlobal("fetch", fetch);
    await listCaseExpenses(7, "token");
    expect(fetch.mock.calls[0][0]).toContain("/api/v1/expenses?case_id=7");
  });
});
