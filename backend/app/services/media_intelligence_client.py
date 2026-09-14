import json
import os
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class MediaIntelligenceError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class MediaIntelligenceClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (
            base_url or os.environ.get("MEDIA_INTELLIGENCE_URL", "http://localhost:8003")
        ).rstrip("/")

    def store_transcript(self, video_id: str, segments: list, info) -> dict:
        serialized_segments = []
        for segment in segments:
            serialized_segments.append(
                {
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "avg_logprob": getattr(segment, "avg_logprob", None),
                    "words": [
                        {
                            "word": word.word,
                            "start": word.start,
                            "end": word.end,
                            "probability": word.probability,
                        }
                        for word in (getattr(segment, "words", None) or [])
                    ],
                }
            )
        info_payload = {
            "language": getattr(info, "language", None),
            "duration": getattr(info, "duration", None),
        }
        return self._request(
            "POST",
            "/internal/transcripts",
            {"video_id": video_id, "segments": serialized_segments, "info": info_payload},
        )

    def get_transcript(self, video_id: str) -> dict:
        return self._request("GET", f"/internal/videos/{video_id}/transcript")

    def get_transcript_segments(self, transcript_id: str) -> list[dict]:
        return self._request(
            "POST", "/internal/transcripts/segments", {"transcript_id": transcript_id}
        )

    def get_transcript_words(
        self, video_id: str, clip_start: float, clip_end: float
    ) -> list[dict]:
        return self._request(
            "POST",
            "/internal/transcripts/words",
            {
                "video_id": video_id,
                "clip_start": clip_start,
                "clip_end": clip_end,
            },
        )

    def delete_transcript_for_video(self, video_id: str) -> dict:
        return self._request(
            "DELETE",
            f"/internal/videos/{video_id}/transcript",
            caller="workspace-asset",
        )

    def create_semantic_segments(self, db_segments: list[dict]) -> list[dict]:
        return self._request(
            "POST", "/internal/intelligence/semantic-segments", {"segments": db_segments}
        )

    def generate_candidate_segments(
        self, semantic_chunks: list[dict], visual_scenes: list | None = None
    ) -> list[dict]:
        return self._request(
            "POST",
            "/internal/intelligence/candidates",
            {"semantic_chunks": semantic_chunks, "visual_scenes": visual_scenes or []},
        )

    def optimize_hooks(self, video_id: str, candidates: list[dict]) -> list[dict]:
        return self._request(
            "POST",
            "/internal/intelligence/hooks",
            {"video_id": video_id, "candidates": candidates},
        )

    def rank_candidates(
        self, candidates: list[dict], visual_scenes: list, top_n: int = 15
    ) -> list[dict]:
        return self._request(
            "POST",
            "/internal/intelligence/rank",
            {"candidates": candidates, "visual_scenes": visual_scenes, "top_n": top_n},
        )

    def analyze_with_llm(self, transcript: str, custom_instruction: Optional[str] = None) -> dict:
        return self._request(
            "POST",
            "/internal/intelligence/analyze",
            {"transcript": transcript, "custom_instruction": custom_instruction},
        )

    def _request(
        self,
        method: str,
        path: str,
        payload: Optional[dict] = None,
        caller: str = "processing-worker",
    ):
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"X-Internal-Caller": caller}
        if data is not None:
            headers["Content-Type"] = "application/json"

        request = Request(
            f"{self.base_url}{path}", data=data, headers=headers, method=method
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
            raise MediaIntelligenceError(error.code, str(detail)) from error
        except URLError as error:
            raise MediaIntelligenceError(
                502, "Media Intelligence service is unavailable"
            ) from error
