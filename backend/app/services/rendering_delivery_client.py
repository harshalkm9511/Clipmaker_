import json
import os
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class RenderingDeliveryError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class RenderingDeliveryClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (
            base_url
            or os.environ.get("RENDERING_DELIVERY_URL", "http://localhost:8004")
        ).rstrip("/")

    def render_selected_clip(
        self,
        job_id: str,
        video_id: str,
        video_path: str,
        candidate: dict,
        clip_index: int,
    ) -> dict:
        return self._request(
            "POST",
            "/internal/rendering/clips",
            {
                "job_id": job_id,
                "video_id": video_id,
                "video_path": video_path,
                "candidate": candidate,
                "clip_index": clip_index,
            },
        )

    def get_clips_for_job(self, job_id: str, caller: str = "processing-orchestrator") -> list[dict]:
        return self._request(
            "GET", f"/internal/rendering/jobs/{job_id}/clips", caller=caller
        )

    def get_clip(self, clip_id: str, caller: str = "gateway") -> dict:
        return self._request(
            "GET", f"/internal/rendering/clips/{clip_id}", caller=caller
        )

    def delete_clip(self, clip_id: str, caller: str = "gateway") -> dict:
        return self._request(
            "DELETE", f"/internal/rendering/clips/{clip_id}", caller=caller
        )

    def _request(self, method: str, path: str, payload: Optional[dict] = None, caller: str = "processing-worker"):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = Request(
            f"{self.base_url}{path}",
            data=data,
            headers={
                **({"Content-Type": "application/json"} if data is not None else {}),
                "X-Internal-Caller": caller,
            },
            method=method,
        )
        try:
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.reason
            try:
                response_data = json.loads(error.read().decode("utf-8"))
                detail = response_data.get("detail", detail)
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
            raise RenderingDeliveryError(error.code, str(detail)) from error
        except URLError as error:
            raise RenderingDeliveryError(
                502, "Rendering/Delivery service is unavailable"
            ) from error
