from app.application.ports.billing_repository import BillingRepository
from app.domain.invoice import Invoice, PaymentStatus


class GetClientInvoicesUseCase:
    """
    UC14 – Query Invoices (List with filters)
    Allows the client to view the list of invoices related to the services provided to them.
    """

    def __init__(self, invoice_repository: BillingRepository):
        self.invoice_repository = invoice_repository

    def execute(
        self, client_id: int, status_filter: PaymentStatus | None = None
    ) -> list[Invoice]:
        return self.invoice_repository.list_client_invoices(
            client_id=client_id, status_filter=status_filter
        )


class GetInvoiceDetailUseCase:
    """
    UC14 – Query Invoices (Detail)
    Allows the client to view all the details of a specific invoice,
    including its consolidated expenses, ensuring access validation.
    """

    def __init__(self, invoice_repository: BillingRepository):
        self.invoice_repository = invoice_repository

    def execute(self, invoice_id: int, client_id: int) -> Invoice | None:
        return self.invoice_repository.get_client_invoice(
            invoice_id=invoice_id, client_id=client_id
        )
