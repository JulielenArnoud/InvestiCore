from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.case_model import CaseModel


class InvoiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_client_id(
        self, client_id: int, status: Optional[str] = None
    ) -> List[InvoiceModel]:
        """
        UC14: Retrieves all invoices associated with the cases of a given client.
        Allows optional filtering by payment status.
        """
        query = (
            self.db.query(InvoiceModel)
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(CaseModel.client_id == client_id)
        )
        if status:
            query = query.filter(InvoiceModel.payment_status == status)

        return query.all()

    def get_by_id_and_client(
        self, invoice_id: int, client_id: int
    ) -> Optional[InvoiceModel]:
        """
        UC14: Retrieves the details of a specific invoice of a client,
        loading all associated expenses. Ensures that another client does not have access.
        """
        return (
            self.db.query(InvoiceModel)
            .options(joinedload(InvoiceModel.expenses))
            .join(CaseModel, InvoiceModel.case_id == CaseModel.id)
            .filter(InvoiceModel.id == invoice_id, CaseModel.client_id == client_id)
            .first()
        )
