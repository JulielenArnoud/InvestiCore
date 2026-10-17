"""Storage boundary for encrypted expense receipt files."""

from typing import Protocol

from app.domain.expense import ExpenseReceipt


class ExpenseReceiptStorage(Protocol):
    def save(
        self, filename: str, content_type: str, content: bytes
    ) -> ExpenseReceipt: ...

    def read(self, storage_key: str) -> bytes: ...

    def delete(self, storage_key: str) -> None: ...
