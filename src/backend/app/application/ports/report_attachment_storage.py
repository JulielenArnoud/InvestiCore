"""Boundary for immutable report attachment bytes."""

from typing import Protocol

from app.application.ports.diligence_report_repository import StoredAttachment


class ReportAttachmentStorage(Protocol):
    def save(
        self,
        report_id: int | None,
        filename: str,
        content_type: str,
        content: bytes,
    ) -> StoredAttachment: ...

    def read(self, storage_key: str) -> bytes: ...

    def delete(self, storage_key: str) -> None: ...
