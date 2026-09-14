import json
import os
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class IdentityClientError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class IdentityClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (
            base_url or os.environ.get("IDENTITY_SERVICE_URL", "http://localhost:8005")
        ).rstrip("/")

    def register_user(self, email: str, password: str) -> dict:
        return self._request("POST", "/internal/register", {"email": email, "password": password})

    def login(self, email: str, password: str) -> dict:
        return self._request("POST", "/internal/login", {"email": email, "password": password})

    def get_user_by_id(self, user_id: str) -> dict:
        return self._request("GET", f"/internal/users/{user_id}")

    def _request(self, method: str, path: str, payload: Optional[dict] = None):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"X-Internal-Caller": "backend"}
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
            raise IdentityClientError(error.code, str(detail)) from error
        except URLError as error:
            raise IdentityClientError(502, "Identity service is unavailable") from error
