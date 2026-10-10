from typing import List, Optional
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.repositories.sqlalchemy_invoice_repository import InvoiceRepository


class GetClientInvoicesUseCase:
    """
    UC14 – Query Invoices (List with filters)
    Allows the client to view the list of invoices related to the services provided to them.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(
        self, client_id: int, status_filter: Optional[str] = None
    ) -> List[InvoiceModel]:
        return self.invoice_repository.get_by_client_id(
            client_id=client_id, status=status_filter
        )


class GetInvoiceDetailUseCase:
    """
    UC14 – Query Invoices (Detail)
    Allows the client to view all the details of a specific invoice,
    including its consolidated expenses, ensuring access validation.
    """

    def __init__(self, invoice_repository: InvoiceRepository):
        self.invoice_repository = invoice_repository

    def execute(self, invoice_id: int, client_id: int) -> Optional[InvoiceModel]:
        return self.invoice_repository.get_by_id_and_client(
            invoice_id=invoice_id, client_id=client_id
        )
