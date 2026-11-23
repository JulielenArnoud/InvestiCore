import pytest

from app.application.use_cases.forensic_extraction import ForensicExtractionUseCase
from app.domain.forensic_extraction import ExtractionStatus
from app.infrastructure.adapters.florence_client import FlorenceClient
from app.infrastructure.adapters.florence_forensic_extraction_adapter import (
    FlorenceForensicExtractionAdapter,
)


@pytest.fixture
def adapter():
    return FlorenceForensicExtractionAdapter(FlorenceClient())


def test_start_returns_the_job_id_as_extraction_id(adapter):
    assert adapter.start_extraction(42, "DEVICE-001").startswith("FL-")


def test_progress_goes_from_pending_to_completed_with_report(adapter):
    extraction_id = adapter.start_extraction(42, "DEVICE-001")

    first = adapter.get_progress(extraction_id)
    assert first.status is ExtractionStatus.PENDING
    assert first.percentage == 0
    assert first.report is None

    middle = adapter.get_progress(extraction_id)
    assert middle.status is ExtractionStatus.RUNNING
    assert middle.percentage == 25

    adapter.get_progress(extraction_id)
    adapter.get_progress(extraction_id)
    last = adapter.get_progress(extraction_id)
    assert last.status is ExtractionStatus.COMPLETED
    assert last.percentage == 100
    assert last.report.recovered_files == 3
    assert last.report.integrity_hash == f"sha256:florence-{extraction_id}"


def test_tool_error_becomes_failed_status(adapter):
    extraction_id = adapter.start_extraction(42, "ERR-DEVICE")
    assert adapter.get_progress(extraction_id).status is ExtractionStatus.FAILED


def test_case_id_is_translated_to_the_tool_reference():
    client = FlorenceClient()
    adapter = FlorenceForensicExtractionAdapter(client)
    job_id = adapter.start_extraction(42, "DEVICE-001")
    assert client._jobs[job_id]["case"] == "CASE-000042"


def test_unknown_tool_status_is_rejected():
    class StrangeClient(FlorenceClient):
        def job_status(self, job_id):
            return {"state": "PAUSED", "percent": 10}

    adapter = FlorenceForensicExtractionAdapter(StrangeClient())
    job_id = adapter.start_extraction(1, "DEVICE-001")
    with pytest.raises(ValueError, match="desconhecido"):
        adapter.get_progress(job_id)


def test_existing_use_case_works_with_the_new_adapter_unchanged(adapter):
    use_case = ForensicExtractionUseCase(adapter)
    extraction_id = use_case.start(42, "DEVICE-001")
    assert use_case.get_progress(extraction_id).extraction_id == extraction_id
