from typing import Protocol

from app.domain.forensic_extraction import ExtractionProgress


class ForensicExtractionAdapter(Protocol):
    def start_extraction(self, case_id: int, device_id: str) -> str: ...

    def get_progress(self, extraction_id: str) -> ExtractionProgress: ...


class ForensicExtractionUseCase:
    def __init__(self, extraction_adapter: ForensicExtractionAdapter):
        self._extraction_adapter = extraction_adapter

    def start(self, case_id: int, device_id: str) -> str:
        return self._extraction_adapter.start_extraction(case_id, device_id)

    def get_progress(self, extraction_id: str) -> ExtractionProgress:
        return self._extraction_adapter.get_progress(extraction_id)
