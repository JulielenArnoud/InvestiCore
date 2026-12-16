import time

from app.application.use_cases.forensic_extraction import ForensicExtractionUseCase
from app.domain.forensic_extraction import ExtractionStatus
from app.infrastructure.adapters.simulated_forensic_extraction_adapter import (
    SimulatedForensicExtractionAdapter,
)


def test_forensic_extraction_is_queued_with_initial_progress():
    use_case = ForensicExtractionUseCase(
        SimulatedForensicExtractionAdapter(step_delay_seconds=0.1)
    )

    extraction_id = use_case.start(case_id=42, device_id="DEVICE-001")
    progress = use_case.get_progress(extraction_id)

    print(f"Extracao iniciada: {progress.status}, {progress.percentage}%")
    assert extraction_id
    assert progress.status in {ExtractionStatus.PENDING, ExtractionStatus.RUNNING}
    assert progress.percentage == 0
    assert progress.report is None


def test_forensic_extraction_reports_progress_and_generates_a_sample_report():
    use_case = ForensicExtractionUseCase(
        SimulatedForensicExtractionAdapter(step_delay_seconds=0.02)
    )

    extraction_id = use_case.start(case_id=42, device_id="DEVICE-001")
    observed_percentages = set()
    timeout = time.monotonic() + 1
    last_percentage = None

    while time.monotonic() < timeout:
        progress = use_case.get_progress(extraction_id)
        observed_percentages.add(progress.percentage)
        if progress.percentage != last_percentage:
            print(f"Progresso da extracao: {progress.status}, {progress.percentage}%")
            last_percentage = progress.percentage
        if progress.status is ExtractionStatus.COMPLETED:
            break
        time.sleep(0.005)

    assert progress.status is ExtractionStatus.COMPLETED
    assert progress.percentage == 100
    assert any(0 < percentage < 100 for percentage in observed_percentages)
    assert progress.report is not None
    assert progress.report.recovered_files > 0
    assert progress.report.integrity_hash.startswith("sha256:")
    print(f"Relatorio gerado: {progress.report.recovered_files} arquivos recuperados")
    print(f"Hash de integridade: {progress.report.integrity_hash}")
