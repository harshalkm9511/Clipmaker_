import json
import os
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ProcessingOrchestratorError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ProcessingOrchestratorClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (
            base_url or os.environ.get("PROCESSING_ORCHESTRATOR_URL", "http://localhost:8001")
        ).rstrip("/")

    def create_and_dispatch(
        self, video_id: str, custom_instruction: Optional[str], user_id: str
    ) -> dict:
        return self._request(
            "POST",
            "/internal/jobs",
            user_id,
            {"video_id": video_id, "custom_instruction": custom_instruction},
        )

    def get_job_for_user(self, job_id: str, user_id: str) -> dict:
        return self._request("GET", f"/internal/jobs/{job_id}", user_id)

    def get_jobs_for_video_for_user(self, video_id: str, user_id: str) -> list[dict]:
        return self._request("GET", f"/internal/videos/{video_id}/jobs", user_id)

    def get_job_for_worker(self, job_id: str) -> dict:
        return self._request(
            "GET", f"/internal/worker/jobs/{job_id}", caller="processing-worker"
        )

    def update_job_status_for_worker(
        self, job_id: str, status: str, error: Optional[str] = None
    ) -> dict:
        return self._request(
            "PATCH",
            f"/internal/worker/jobs/{job_id}/status",
            payload={"status": status, "error": error},
            caller="processing-worker",
        )

    def _request(
        self,
        method: str,
        path: str,
        user_id: Optional[str] = None,
        payload: Optional[dict] = None,
        caller: Optional[str] = None,
    ):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {}
        if user_id:
            headers["X-Internal-User-Id"] = user_id
        if caller:
            headers["X-Internal-Caller"] = caller
        if data is not None:
            headers["Content-Type"] = "application/json"

        request = Request(
            f"{self.base_url}{path}", data=data, headers=headers, method=method
        )
        try:
            with urlopen(request, timeout=10) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.reason
            try:
                response_data = json.loads(error.read().decode("utf-8"))
                detail = response_data.get("detail", detail)
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
            raise ProcessingOrchestratorError(error.code, str(detail)) from error
        except URLError as error:
            raise ProcessingOrchestratorError(
                502, "Processing orchestrator is unavailable"
            ) from error
