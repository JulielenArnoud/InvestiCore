"""Adapter pattern applied to the forensic extraction (RF13).

The system talks to extraction tools through `ForensicExtractionAdapter`
(`start_extraction` and `get_progress`). The Florence client speaks another
language (`submit_job` and `job_status`, other arguments and other statuses).
This class translates one into the other, so the use case does not change.
"""

from __future__ import annotations

from app.domain.forensic_extraction import (
    ExtractionProgress,
    ExtractionStatus,
    ForensicExtractionReport,
)
from app.infrastructure.adapters.florence_client import FlorenceClient

# Vocabulário da Florence traduzido para o vocabulário do sistema
_STATUS_MAP = {
    "QUEUED": ExtractionStatus.PENDING,
    "PROCESSING": ExtractionStatus.RUNNING,
    "DONE": ExtractionStatus.COMPLETED,
    "ERROR": ExtractionStatus.FAILED,
}


class FlorenceForensicExtractionAdapter:
    """Expose the Florence client through the extraction port."""

    def __init__(self, client: FlorenceClient) -> None:
        self._client = client

    def start_extraction(self, case_id: int, device_id: str) -> str:
        # O sistema usa o id numérico do caso; a Florence quer uma referência em texto
        response = self._client.submit_job(
            device_serial=device_id,
            case_reference=f"CASE-{case_id:06d}",
        )
        return response["job_id"]

    def get_progress(self, extraction_id: str) -> ExtractionProgress:
        raw = self._client.job_status(extraction_id)

        try:
            status = _STATUS_MAP[raw["state"]]
        except KeyError:
            raise ValueError(
                f"Status desconhecido da ferramenta: '{raw['state']}'."
            ) from None

        report = None
        if status is ExtractionStatus.COMPLETED:
            output = raw["output"]
            report = ForensicExtractionReport(
                summary=f"Florence extraction finished for job {extraction_id}",
                recovered_files=output["files_found"],
                integrity_hash=output["sha256"],
            )

        return ExtractionProgress(
            extraction_id=extraction_id,
            status=status,
            percentage=int(raw["percent"]),
            report=report,
        )