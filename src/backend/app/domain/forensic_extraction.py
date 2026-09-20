from dataclasses import dataclass
from enum import StrEnum


class ExtractionStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class ForensicExtractionReport:
    summary: str
    recovered_files: int
    integrity_hash: str


@dataclass(frozen=True)
class ExtractionProgress:
    extraction_id: str
    status: ExtractionStatus
    percentage: int
    report: ForensicExtractionReport | None = None
