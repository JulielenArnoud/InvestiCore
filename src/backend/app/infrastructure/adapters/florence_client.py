"""Simulated client of an external forensic tool ("Florence").

It stands for a third-party SDK that the project cannot change. Its interface
(method names, arguments and status vocabulary) differs from the one the
system expects, which is why an adapter is needed.
"""

from __future__ import annotations

from itertools import count


class FlorenceClient:
    """Fake vendor SDK: each status query moves the job forward by 25%."""

    def __init__(self) -> None:
        self._jobs: dict[str, dict] = {}
        self._ids = count(1)

    def submit_job(self, device_serial: str, case_reference: str) -> dict:
        job_id = f"FL-{next(self._ids):05d}"
        self._jobs[job_id] = {"serial": device_serial, "case": case_reference, "polls": 0}
        return {"job_id": job_id}

    def job_status(self, job_id: str) -> dict:
        job = self._jobs[job_id]
        polls = job["polls"]
        job["polls"] += 1

        # Serial começando com ERR simula falha da ferramenta
        if job["serial"].upper().startswith("ERR"):
            return {"state": "ERROR", "percent": 0}

        percent = min(100, polls * 25)
        if percent == 0:
            return {"state": "QUEUED", "percent": 0}
        if percent < 100:
            return {"state": "PROCESSING", "percent": percent}
        return {
            "state": "DONE",
            "percent": 100,
            "output": {"files_found": 3, "sha256": f"sha256:florence-{job_id}"},
        }