from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class QuerySpec:
    query_id: str
    text: str
    motif_id: str
    motif_label: str


@dataclass
class CommentRecord:
    text: str
    published_at: datetime | None = None
    like_count: int = 0
    category: str = "other"


@dataclass
class VideoRecord:
    video_id: str
    title: str
    description: str
    channel_id: str
    channel_title: str
    published_at: datetime
    duration_seconds: int
    view_count: int
    like_count: int
    comment_count: int
    query_ids: set[str] = field(default_factory=set)
    motif_ids: set[str] = field(default_factory=set)
    matched_queries: list[str] = field(default_factory=list)
    comments: list[CommentRecord] = field(default_factory=list)
    noise_flags: set[str] = field(default_factory=set)
    motif_noise_flags: dict[str, set[str]] = field(default_factory=dict)
    duplicate_of: str | None = None

    def format_class(self, short_max_seconds: int) -> str:
        return "short_video" if self.duration_seconds <= short_max_seconds else "long_video"

    def age_days(self, now: datetime) -> float:
        delta = now - self.published_at
        return max(delta.total_seconds() / 86400.0, 1.0 / 24.0)

    def views_per_day(self, now: datetime) -> float:
        return self.view_count / self.age_days(now)

    def engagement_rate(self) -> float:
        if self.view_count <= 0:
            return 0.0
        return (self.like_count + self.comment_count) / self.view_count
