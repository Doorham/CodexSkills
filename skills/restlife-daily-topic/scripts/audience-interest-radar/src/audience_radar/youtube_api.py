from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Iterable

from .analysis import parse_iso8601_duration
from .models import CommentRecord, VideoRecord


class YouTubeAPIError(RuntimeError):
    pass


def parse_youtube_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _chunks(items: list[str], size: int) -> Iterable[list[str]]:
    for index in range(0, len(items), size):
        yield items[index : index + size]


class YouTubeDataAPI:
    """Minimal, auditable YouTube Data API v3 client using only stdlib."""

    base_url = "https://www.googleapis.com/youtube/v3"

    def __init__(
        self,
        api_key: str,
        *,
        timeout_seconds: float = 20.0,
        request_pause_seconds: float = 0.05,
    ) -> None:
        if not api_key.strip():
            raise ValueError("YouTube API key 不能为空")
        self._api_key = api_key.strip()
        self.timeout_seconds = timeout_seconds
        self.request_pause_seconds = request_pause_seconds

    def _request_json(self, resource: str, params: dict[str, Any]) -> dict[str, Any]:
        safe_params = {key: value for key, value in params.items() if value is not None}
        safe_params["key"] = self._api_key
        url = f"{self.base_url}/{resource}?{urllib.parse.urlencode(safe_params)}"
        request = urllib.request.Request(
            url,
            headers={"Accept": "application/json", "User-Agent": "audience-interest-radar/0.1"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            reason = "unknown"
            try:
                body = json.loads(exc.read().decode("utf-8", errors="replace"))
                errors = body.get("error", {}).get("errors", [])
                reason = errors[0].get("reason", reason) if errors else reason
            except (ValueError, AttributeError, IndexError):
                pass
            safe_reason = str(reason).replace(self._api_key, "[REDACTED]")
            raise YouTubeAPIError(
                f"YouTube {resource} 请求失败：HTTP {exc.code}，reason={safe_reason}"
            ) from None
        except urllib.error.URLError as exc:
            reason = str(getattr(exc, "reason", "network error")).replace(self._api_key, "[REDACTED]")
            raise YouTubeAPIError(f"YouTube {resource} 网络失败：{reason}") from None
        except TimeoutError:
            raise YouTubeAPIError(f"YouTube {resource} 请求超时") from None
        finally:
            if self.request_pause_seconds > 0:
                time.sleep(self.request_pause_seconds)
        return payload

    def search(
        self,
        query: str,
        *,
        region_code: str,
        language: str,
        published_after: datetime,
        max_results: int,
    ) -> list[dict[str, Any]]:
        payload = self._request_json(
            "search",
            {
                "part": "snippet",
                "type": "video",
                "q": query,
                "regionCode": region_code,
                "relevanceLanguage": language,
                "publishedAfter": published_after.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
                "maxResults": min(max_results, 50),
                "order": "relevance",
                "safeSearch": "moderate",
            },
        )
        results: list[dict[str, Any]] = []
        for item in payload.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            snippet = item.get("snippet", {})
            if not video_id:
                continue
            results.append(
                {
                    "video_id": video_id,
                    "title": snippet.get("title", ""),
                    "description": snippet.get("description", ""),
                    "channel_id": snippet.get("channelId", ""),
                    "channel_title": snippet.get("channelTitle", ""),
                    "published_at": snippet.get("publishedAt"),
                }
            )
        return results

    def videos(self, video_ids: list[str]) -> list[VideoRecord]:
        records: list[VideoRecord] = []
        for batch in _chunks(video_ids, 50):
            payload = self._request_json(
                "videos",
                {
                    "part": "snippet,contentDetails,statistics",
                    "id": ",".join(batch),
                    "maxResults": len(batch),
                },
            )
            for item in payload.get("items", []):
                snippet = item.get("snippet", {})
                details = item.get("contentDetails", {})
                stats = item.get("statistics", {})
                published = snippet.get("publishedAt")
                if not item.get("id") or not published:
                    continue
                records.append(
                    VideoRecord(
                        video_id=item["id"],
                        title=snippet.get("title", ""),
                        description=snippet.get("description", ""),
                        channel_id=snippet.get("channelId", ""),
                        channel_title=snippet.get("channelTitle", ""),
                        published_at=parse_youtube_datetime(published),
                        duration_seconds=parse_iso8601_duration(details.get("duration", "PT0S")),
                        view_count=int(stats.get("viewCount", 0)),
                        like_count=int(stats.get("likeCount", 0)),
                        comment_count=int(stats.get("commentCount", 0)),
                    )
                )
        return records

    def comments(self, video_id: str, *, max_comments: int) -> list[CommentRecord]:
        comments: list[CommentRecord] = []
        page_token: str | None = None
        while len(comments) < max_comments:
            try:
                payload = self._request_json(
                    "commentThreads",
                    {
                        "part": "snippet",
                        "videoId": video_id,
                        "maxResults": min(100, max_comments - len(comments)),
                        "order": "relevance",
                        "textFormat": "plainText",
                        "pageToken": page_token,
                    },
                )
            except YouTubeAPIError as exc:
                if "commentsDisabled" in str(exc) or "videoNotFound" in str(exc):
                    return comments
                raise
            for item in payload.get("items", []):
                top = item.get("snippet", {}).get("topLevelComment", {}).get("snippet", {})
                text = str(top.get("textDisplay", "")).strip()
                if not text:
                    continue
                published = top.get("publishedAt")
                comments.append(
                    CommentRecord(
                        text=text,
                        published_at=parse_youtube_datetime(published) if published else None,
                        like_count=int(top.get("likeCount", 0)),
                    )
                )
            page_token = payload.get("nextPageToken")
            if not page_token:
                break
        return comments[:max_comments]
