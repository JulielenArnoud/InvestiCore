from threading import Lock, Thread
from time import sleep
from uuid import uuid4

from app.domain.forensic_extraction import (
    ExtractionProgress,
    ExtractionStatus,
    ForensicExtractionReport,
)


class SimulatedForensicExtractionAdapter:
    def __init__(self, step_delay_seconds: float = 0.1):
        self._step_delay_seconds = step_delay_seconds
        self._progress_by_id: dict[str, ExtractionProgress] = {}
        self._lock = Lock()

    def start_extraction(self, case_id: int, device_id: str) -> str:
        extraction_id = str(uuid4())
        with self._lock:
            self._progress_by_id[extraction_id] = ExtractionProgress(
                extraction_id=extraction_id,
                status=ExtractionStatus.PENDING,
                percentage=0,
            )
        # A extração roda numa thread daemon para a rota responder na hora (202);
        # o andamento é consultado depois por get_progress.
        Thread(
            target=self._run_extraction,
            args=(extraction_id, case_id, device_id),
            daemon=True,
        ).start()
        return extraction_id

    def get_progress(self, extraction_id: str) -> ExtractionProgress:
        with self._lock:
            # Levanta KeyError para um id desconhecido (a rota converte em 404).
            return self._progress_by_id[extraction_id]

    def _run_extraction(self, extraction_id: str, case_id: int, device_id: str) -> None:
        self._set_progress(extraction_id, ExtractionStatus.RUNNING, 0)
        for percentage in (25, 50, 75):
            sleep(self._step_delay_seconds)
            self._set_progress(extraction_id, ExtractionStatus.RUNNING, percentage)

        sleep(self._step_delay_seconds)
        report = ForensicExtractionReport(
            summary=(
                f"Simulated forensic extraction for device {device_id} in case {case_id}"
            ),
            recovered_files=3,
            integrity_hash="sha256:simulated-forensic-extraction",
        )
        self._set_progress(
            extraction_id,
            ExtractionStatus.COMPLETED,
            100,
            report,
        )

    def _set_progress(
        self,
        extraction_id: str,
        status: ExtractionStatus,
        percentage: int,
        report: ForensicExtractionReport | None = None,
    ) -> None:
        with self._lock:
            self._progress_by_id[extraction_id] = ExtractionProgress(
                extraction_id=extraction_id,
                status=status,
                percentage=percentage,
                report=report,
            )
