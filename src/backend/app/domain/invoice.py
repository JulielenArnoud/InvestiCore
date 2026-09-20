from datetime import date

class Invoice:  # Fatura
    def __init__(self, invoice_id: int, total_amount: float, issue_date: date, payment_status: str):
        self.invoice_id = invoice_id            # idFatura
        self.total_amount = total_amount        # valorTotal
        self.issue_date = issue_date            # dataEmissao
        self.payment_status = payment_status    # statusPagamento