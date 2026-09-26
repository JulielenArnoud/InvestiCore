from app.forensic_extraction_router import (
    ForensicExtractionRequest,
    get_extraction_progress,
    start_extraction,
)


def test_start_endpoint_returns_an_extraction_that_can_be_tracked():
    started = start_extraction(
        ForensicExtractionRequest(case_id=42, device_id="DEVICE-001"),
        user=None,
    )

    progress = get_extraction_progress(started.extraction_id, user=None)

    assert started.extraction_id
    assert progress.percentage == 0
