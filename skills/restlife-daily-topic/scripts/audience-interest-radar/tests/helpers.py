from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path

from audience_radar.models import CommentRecord, VideoRecord


ROOT = Path(__file__).resolve().parents[1]


def load_example_config() -> dict:
    with (ROOT / "config.example.json").open("r", encoding="utf-8") as handle:
        return json.load(handle)


class FixtureProvider:
    def __init__(self) -> None:
        with (ROOT / "tests" / "fixtures" / "sample_dataset.json").open("r", encoding="utf-8") as handle:
            self.data = json.load(handle)

    def search(self, query: str, **_: object) -> list[dict]:
        return [{"video_id": video_id} for video_id in self.data["search"].get(query, [])]

    def videos(self, video_ids: list[str]) -> list[VideoRecord]:
        selected = []
        wanted = set(video_ids)
        for item in self.data["videos"]:
            if item["video_id"] not in wanted:
                continue
            values = copy.deepcopy(item)
            values["published_at"] = datetime.fromisoformat(values["published_at"].replace("Z", "+00:00"))
            selected.append(VideoRecord(**values))
        return selected

    def comments(self, video_id: str, *, max_comments: int) -> list[CommentRecord]:
        return [CommentRecord(**item) for item in self.data["comments"].get(video_id, [])[:max_comments]]


class AllFailProvider:
    def __init__(self, secret: str = "unit-test-secret-sentinel") -> None:
        self.secret = secret

    def search(self, query: str, **_: object) -> list[dict]:
        raise RuntimeError(
            f"HTTP 400 https://www.googleapis.com/youtube/v3/search?part=snippet&key={self.secret}"
        )

    def videos(self, video_ids: list[str]) -> list[VideoRecord]:
        raise AssertionError("全部查询失败时不得请求视频详情")

    def comments(self, video_id: str, *, max_comments: int) -> list[CommentRecord]:
        raise AssertionError("全部查询失败时不得请求评论")


class PartialFailProvider(FixtureProvider):
    def search(self, query: str, **kwargs: object) -> list[dict]:
        if query == "country cottage slow life no luxury":
            raise RuntimeError("HTTP 503 temporary upstream failure")
        return super().search(query, **kwargs)
