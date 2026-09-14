import json
import os
import uuid
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class WorkspaceAssetError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class WorkspaceAssetClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (
            base_url or os.environ.get("WORKSPACE_ASSET_URL", "http://localhost:8002")
        ).rstrip("/")

    def create_project(self, name: str, user_id: str) -> dict:
        return self._request("POST", "/internal/projects", user_id, {"name": name})

    def list_projects(self, user_id: str) -> list[dict]:
        return self._request("GET", "/internal/projects", user_id)

    def get_project(self, project_id: str, user_id: str) -> dict:
        return self._request("GET", f"/internal/projects/{project_id}", user_id)

    def delete_project(self, project_id: str, user_id: str) -> dict:
        return self._request("DELETE", f"/internal/projects/{project_id}", user_id)

    def upload_video(
        self, project_id: str, filename: str, file_object, user_id: str
    ) -> dict:
        boundary = f"----ClipmakerBoundary{uuid.uuid4().hex}"
        file_data = file_object.read()
        body = b"".join(
            [
                f"--{boundary}\r\n".encode(),
                b'Content-Disposition: form-data; name="project_id"\r\n\r\n',
                project_id.encode(),
                b"\r\n",
                f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode(),
                file_data,
                f"\r\n--{boundary}--\r\n".encode(),
            ]
        )
        return self._request(
            "POST",
            "/internal/videos/upload",
            user_id,
            data=body,
            content_type=f"multipart/form-data; boundary={boundary}",
        )

    def get_video_processing_context(
        self, video_id: str, user_id: Optional[str] = None
    ) -> dict:
        if user_id:
            return self._request(
                "GET", f"/internal/videos/{video_id}/processing-context", user_id
            )
        return self._request(
            "GET",
            f"/internal/videos/{video_id}/processing-context",
            caller="processing-worker",
        )

    def delete_video(self, video_id: str, user_id: str) -> dict:
        return self._request("DELETE", f"/internal/videos/{video_id}", user_id)

    def _request(
        self,
        method: str,
        path: str,
        user_id: Optional[str] = None,
        payload: Optional[dict] = None,
        data: Optional[bytes] = None,
        content_type: Optional[str] = None,
        caller: Optional[str] = None,
    ):
        if payload is not None and data is not None:
            raise ValueError("Provide either payload or data, not both")
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")

        headers = {}
        if user_id:
            headers["X-Internal-User-Id"] = user_id
        elif caller:
            headers["X-Internal-Caller"] = caller
        if data is not None:
            headers["Content-Type"] = content_type or "application/json"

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
            raise WorkspaceAssetError(error.code, str(detail)) from error
        except URLError as error:
            raise WorkspaceAssetError(502, "Workspace/Asset service is unavailable") from error
