from app.presentation.api.v1.forensic_extractions import (
    ForensicExtractionRequest,
    get_extraction_progress,
    start_extraction,
)


def test_start_endpoint_returns_an_extraction_that_can_be_tracked():
    # Chama as funções da rota diretamente, sem passar pelo FastAPI; por isso
    # user=None não aciona a checagem de perfil.
    started = start_extraction(
        ForensicExtractionRequest(case_id=42, device_id="DEVICE-001"),
        user=None,
    )

    progress = get_extraction_progress(started.extraction_id, user=None)

    assert started.extraction_id
    assert progress.percentage == 0


def test_forensic_extraction_routes_require_a_token():
    from fastapi.testclient import TestClient

    from app.main import app

    client = TestClient(app)

    assert client.post("/api/v1/forensic-extractions", json={}).status_code == 401
    assert client.get("/api/v1/forensic-extractions/abc").status_code == 401
