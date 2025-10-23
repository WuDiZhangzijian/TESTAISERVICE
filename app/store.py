import threading
import time
import uuid
from typing import Dict, Any


class InMemoryStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: Dict[str, Dict[str, Any]] = {}

    def create_job(self, feature: str, input_text: str) -> str:
        job_id = str(uuid.uuid4())
        with self._lock:
            self._jobs[job_id] = {
                "job_id": job_id,
                "status": "queued",
                "feature": feature,
                "input_text": input_text,
                "result": None,
                "error": None,
                "chunks": [],
                "created_at": time.time(),
            }
        return job_id

    def get_job(self, job_id: str) -> Dict[str, Any]:
        with self._lock:
            return dict(self._jobs.get(job_id) or {})

    def set_status(self, job_id: str, status: str) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id]["status"] = status

    def add_chunk(self, job_id: str, chunk: str) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id]["chunks"].append(chunk)

    def set_result(self, job_id: str, result: str) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id]["result"] = result

    def set_error(self, job_id: str, error: str) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id]["error"] = error


store = InMemoryStore()