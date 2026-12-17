from __future__ import annotations

import json
import os
import tempfile
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Protocol

from .analysis import (
    HARD_NOISE_FLAGS,
    classify_comments,
    detect_base_noise,
    detect_motif_context_noise,
    mark_bulk_ultra_short,
    mark_duplicate_titles,
    median_or_zero,
    noise_penalty,
    normalized_desire_ratio,
    normalized_engagement_rate,
    normalized_view_velocity,
)
from .config import assert_no_secret_material, query_specs, redact_sensitive_text
from .models import CommentRecord, VideoRecord


class VideoProvider(Protocol):
    def search(
        self,
        query: str,
        *,
        region_code: str,
        language: str,
        published_after: datetime,
        max_results: int,
    ) -> list[dict[str, Any]]: ...

    def videos(self, video_ids: list[str]) -> list[VideoRecord]: ...

    def comments(self, video_id: str, *, max_comments: int) -> list[CommentRecord]: ...


class CollectionFailedError(RuntimeError):
    pass


def _fixed_offset(value: str) -> timezone:
    sign = -1 if value.startswith("-") else 1
    hours, minutes = value.lstrip("+-").split(":", 1)
    return timezone(sign * timedelta(hours=int(hours), minutes=int(minutes)))


def _round(value: float, places: int = 4) -> float:
    return round(float(value), places)


def _excerpt(text: str, maximum: int = 180) -> str:
    clean = " ".join((text or "").split())
    return clean if len(clean) <= maximum else clean[: maximum - 1].rstrip() + "…"


class AudienceInterestPipeline:
    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.specs = query_specs(config)
        self.spec_by_id = {spec.query_id: spec for spec in self.specs}

    def run(self, provider: VideoProvider, *, now: datetime | None = None) -> dict[str, Any]:
        now = now or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        market = self.config["market"]
        collection = self.config["collection"]
        thresholds = self.config["thresholds"]
        published_after = now - timedelta(days=int(collection["lookback_days"]))

        hits: dict[str, dict[str, Any]] = {}
        search_record_count = 0
        search_failures: list[dict[str, str]] = []
        for spec in self.specs:
            try:
                results = provider.search(
                    spec.text,
                    region_code=market["region_code"],
                    language=market["language"],
                    published_after=published_after,
                    max_results=int(collection["results_per_query"]),
                )
            except RuntimeError as exc:
                search_failures.append(
                    {"query_id": spec.query_id, "error": redact_sensitive_text(exc)}
                )
                continue
            search_record_count += len(results)
            for item in results:
                video_id = item.get("video_id")
                if not video_id:
                    continue
                hit = hits.setdefault(
                    video_id,
                    {"query_ids": set(), "motif_ids": set(), "matched_queries": []},
                )
                hit["query_ids"].add(spec.query_id)
                hit["motif_ids"].add(spec.motif_id)
                hit["matched_queries"].append(spec.text)

        videos = provider.videos(sorted(hits)) if hits else []
        for video in videos:
            hit = hits.get(video.video_id, {})
            video.query_ids.update(hit.get("query_ids", set()))
            video.motif_ids.update(hit.get("motif_ids", set()))
            video.matched_queries.extend(hit.get("matched_queries", []))
            video.noise_flags.update(
                detect_base_noise(
                    video,
                    video.matched_queries,
                    ultra_short_max_seconds=int(thresholds["ultra_short_max_seconds"]),
                    minimum_query_overlap=float(thresholds["minimum_query_overlap"]),
                )
            )

        mark_duplicate_titles(videos, float(thresholds["duplicate_title_similarity"]))
        mark_bulk_ultra_short(
            videos,
            ultra_short_max_seconds=int(thresholds["ultra_short_max_seconds"]),
            minimum_count=int(thresholds["bulk_ultra_short_count"]),
        )
        for video in videos:
            for motif_id in video.motif_ids:
                video.motif_noise_flags[motif_id] = detect_motif_context_noise(
                    video,
                    motif_id,
                    ultra_short_max_seconds=int(thresholds["ultra_short_max_seconds"]),
                )

        selected_for_comments = self._select_comment_sample(videos, now)
        comment_failures: list[dict[str, str]] = []
        for video in selected_for_comments:
            try:
                video.comments = provider.comments(
                    video.video_id,
                    max_comments=int(collection["comments_per_video"]),
                )
                classify_comments(video.comments)
            except RuntimeError as exc:
                comment_failures.append(
                    {"video_id": video.video_id, "error": redact_sensitive_text(exc)}
                )

        segments: dict[str, dict[str, list[dict[str, Any]]]] = {}
        for segment in ("long_video", "short_video"):
            candidates: list[dict[str, Any]] = []
            rejected: list[dict[str, Any]] = []
            for motif_id, motif_label in self._motifs():
                result, reasons = self._score_motif(videos, motif_id, motif_label, segment, now)
                if reasons:
                    rejected.append(
                        {
                            "motif_id": motif_id,
                            "motif": motif_label,
                            "segment": segment,
                            "score": result["score"],
                            "reasons": reasons,
                            "support_video_count": result["recent_performance"]["support_video_count"],
                            "distinct_query_count": result["recent_performance"]["distinct_query_count"],
                            "multi_query_support_video_count": result["recent_performance"]["multi_query_support_video_count"],
                            "desire_comment_count": result["desire_comment_evidence"]["desire_comment_count"],
                            "noise_flags": result["noise_flags"],
                        }
                    )
                else:
                    candidates.append(result)
            candidates.sort(key=lambda item: item["score"], reverse=True)
            rejected.sort(key=lambda item: item["score"], reverse=True)
            segments[segment] = {"candidates": candidates, "rejected_candidates": rejected}

        local_tz = _fixed_offset(market.get("timezone_offset", "+08:00"))
        local_now = now.astimezone(local_tz)
        completed_query_count = len(self.specs) - len(search_failures)
        if completed_query_count == 0:
            status = "failed"
            fatal_error: dict[str, str] | None = {
                "code": "all_queries_failed",
                "message": "全部配置查询均失败，未取得可用采集结果；不得替换 current_snapshot。",
            }
        elif search_failures or comment_failures:
            status = "partial"
            fatal_error = None
        else:
            status = "success"
            fatal_error = None
        snapshot = {
            "schema_version": "0.1",
            "run_id": str(uuid.uuid4()),
            "snapshot_date": local_now.date().isoformat(),
            "generated_at": now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
            "source": {
                "platform": "YouTube",
                "interface": "YouTube Data API v3",
                "scope": "search results, public video statistics, sampled public top-level comments",
                "automation_exclusions": ["Pinterest", "TikTok"],
            },
            "market": {
                "region_code": market["region_code"],
                "language": market["language"],
                "timezone_offset": market.get("timezone_offset", "+08:00"),
                "time_scale": f"last_{int(collection['lookback_days'])}_days",
            },
            "output_contract": {
                "content_type": "audience_desire_motif_candidates",
                "does_not_generate_daily_topic": True,
                "long_and_short_separated": True,
            },
            "run_status": {
                "status": status,
                "fatal_error": fatal_error,
            },
            "run_stats": {
                "configured_query_count": len(self.specs),
                "completed_query_count": completed_query_count,
                "search_record_count": search_record_count,
                "unique_video_count": len(videos),
                "comment_video_count": len(selected_for_comments) - len(comment_failures),
                "public_comment_count": sum(len(video.comments) for video in videos),
                "search_failures": search_failures,
                "comment_failures": comment_failures,
            },
            "segments": segments,
        }
        assert_no_secret_material(snapshot)
        return snapshot

    def _motifs(self) -> list[tuple[str, str]]:
        seen: dict[str, str] = {}
        for spec in self.specs:
            seen.setdefault(spec.motif_id, spec.motif_label)
        return list(seen.items())

    def _motif_query_ids(self, video: VideoRecord, motif_id: str) -> set[str]:
        return {
            query_id
            for query_id in video.query_ids
            if query_id in self.spec_by_id and self.spec_by_id[query_id].motif_id == motif_id
        }

    @staticmethod
    def _combined_noise_flags(video: VideoRecord, motif_id: str) -> set[str]:
        return set(video.noise_flags) | set(video.motif_noise_flags.get(motif_id, set()))

    @staticmethod
    def _video_desire_count(video: VideoRecord) -> int:
        return sum(comment.category.startswith("desire_") for comment in video.comments)

    def _representative_sort_key(self, video: VideoRecord, motif_id: str, now: datetime) -> tuple[Any, ...]:
        desire_count = self._video_desire_count(video)
        sampled_comments = len(video.comments)
        desire_ratio = desire_count / sampled_comments if sampled_comments else 0.0
        query_count = len(self._motif_query_ids(video, motif_id))
        return (
            desire_count > 0,
            query_count > 1,
            desire_count,
            desire_ratio,
            query_count,
            video.views_per_day(now),
            video.engagement_rate(),
        )

    def _select_comment_sample(self, videos: list[VideoRecord], now: datetime) -> list[VideoRecord]:
        short_max = int(self.config["thresholds"]["short_max_seconds"])
        limit = int(self.config["collection"]["comment_video_limit_per_motif_segment"])
        selected: dict[str, VideoRecord] = {}
        for motif_id, _ in self._motifs():
            for segment in ("long_video", "short_video"):
                pool = [
                    video
                    for video in videos
                    if motif_id in video.motif_ids
                    and video.format_class(short_max) == segment
                    and not (self._combined_noise_flags(video, motif_id) & HARD_NOISE_FLAGS)
                ]
                pool.sort(
                    key=lambda item: (
                        len(self._motif_query_ids(item, motif_id)) > 1,
                        len(self._motif_query_ids(item, motif_id)),
                        item.views_per_day(now),
                        item.engagement_rate(),
                        item.comment_count,
                    ),
                    reverse=True,
                )
                for video in pool[:limit]:
                    selected[video.video_id] = video
        return list(selected.values())

    def _score_motif(
        self,
        videos: list[VideoRecord],
        motif_id: str,
        motif_label: str,
        segment: str,
        now: datetime,
    ) -> tuple[dict[str, Any], list[str]]:
        thresholds = self.config["thresholds"]
        scoring = self.config["scoring"]
        short_max = int(thresholds["short_max_seconds"])
        matched = [
            video
            for video in videos
            if motif_id in video.motif_ids and video.format_class(short_max) == segment
        ]
        clean = [
            video
            for video in matched
            if not (self._combined_noise_flags(video, motif_id) & HARD_NOISE_FLAGS)
        ]
        clean.sort(key=lambda item: self._representative_sort_key(item, motif_id, now), reverse=True)
        support = clean[: int(scoring["max_support_videos"])]

        query_total = sum(1 for spec in self.specs if spec.motif_id == motif_id)
        total_pool_distinct_queries = len(
            {query_id for video in clean for query_id in self._motif_query_ids(video, motif_id)}
        )
        representative_query_ids = {
            query_id for video in support for query_id in self._motif_query_ids(video, motif_id)
        }
        distinct_queries = len(representative_query_ids)
        multi_query_support_videos = sum(
            len(self._motif_query_ids(video, motif_id)) >= 2 for video in support
        )
        representative_coverage = min(1.0, distinct_queries / max(query_total, 1))
        repeated_support_rate = (
            multi_query_support_videos / len(support) if support else 0.0
        )
        cross_query = representative_coverage * repeated_support_rate
        comments = [comment for video in clean for comment in video.comments]
        category_counts = Counter(comment.category for comment in comments)
        desire_count = category_counts["desire_own_or_live"] + category_counts["desire_copy_lifestyle"]
        desire_ratio = desire_count / len(comments) if comments else 0.0

        median_velocity = median_or_zero(video.views_per_day(now) for video in clean)
        median_engagement = median_or_zero(video.engagement_rate() for video in clean)
        median_age = median_or_zero(video.age_days(now) for video in clean)
        recency = max(0.0, min(1.0, 1.0 - median_age / float(self.config["collection"]["lookback_days"])))
        penalty = noise_penalty(matched, motif_id)

        normalized = {
            "view_velocity": normalized_view_velocity(median_velocity),
            "engagement_rate": normalized_engagement_rate(median_engagement),
            "desire_comment_ratio": normalized_desire_ratio(desire_ratio),
            "cross_query_support": cross_query,
            "recency": recency,
        }
        weights = {key: float(value) for key, value in scoring["weights"].items()}
        weighted = {key: normalized[key] * weights[key] for key in normalized}
        score = max(0.0, sum(weighted.values()) - penalty * float(scoring["noise_penalty_weight"]))

        confidence = "low"
        if (
            score >= float(scoring["high_confidence_score"])
            and distinct_queries >= 3
            and multi_query_support_videos >= 2
            and desire_count >= int(scoring["minimum_desire_comments"])
            and len(support) >= 3
        ):
            confidence = "high"
        elif (
            score >= float(scoring["medium_confidence_score"])
            and distinct_queries >= 2
            and multi_query_support_videos >= 1
            and desire_count >= int(scoring["minimum_desire_comments"])
            and len(support) >= 2
        ):
            confidence = "medium"

        evidence = sorted(
            [comment for comment in comments if comment.category.startswith("desire_")],
            key=lambda item: (item.like_count, len(item.text)),
            reverse=True,
        )[: int(scoring["max_comment_evidence"])]
        all_noise = Counter(
            flag
            for video in matched
            for flag in self._combined_noise_flags(video, motif_id)
        )

        result = {
            "motif_id": motif_id,
            "motif": motif_label,
            "segment": segment,
            "score": _round(score),
            "confidence": confidence,
            "recent_performance": {
                "eligible_video_count": len(clean),
                "support_video_count": len(support),
                "distinct_query_count": distinct_queries,
                "total_pool_distinct_query_count": total_pool_distinct_queries,
                "multi_query_support_video_count": multi_query_support_videos,
                "total_views": sum(video.view_count for video in clean),
                "median_views_per_day": _round(median_velocity, 2),
                "median_engagement_rate": _round(median_engagement),
                "median_age_days": _round(median_age, 2),
            },
            "score_components": {
                "view_velocity": {"raw_median_views_per_day": _round(median_velocity, 2), "normalized": _round(normalized["view_velocity"]), "weighted": _round(weighted["view_velocity"])},
                "engagement_rate": {"raw_median": _round(median_engagement), "normalized": _round(normalized["engagement_rate"]), "weighted": _round(weighted["engagement_rate"])},
                "desire_comment_ratio": {"raw": _round(desire_ratio), "normalized": _round(normalized["desire_comment_ratio"]), "weighted": _round(weighted["desire_comment_ratio"])},
                "cross_query_support": {
                    "representative_distinct_queries": distinct_queries,
                    "total_pool_distinct_queries": total_pool_distinct_queries,
                    "possible_queries": query_total,
                    "multi_query_support_video_count": multi_query_support_videos,
                    "representative_video_count": len(support),
                    "representative_coverage": _round(representative_coverage),
                    "repeated_support_rate": _round(repeated_support_rate),
                    "normalized": _round(cross_query),
                    "weighted": _round(weighted["cross_query_support"]),
                },
                "recency": {"raw_median_age_days": _round(median_age, 2), "normalized": _round(recency), "weighted": _round(weighted["recency"])},
                "noise_penalty": {"raw": _round(penalty), "weight": float(scoring["noise_penalty_weight"]), "deduction": _round(penalty * float(scoring["noise_penalty_weight"]))},
            },
            "desire_comment_evidence": {
                "sampled_comment_count": len(comments),
                "desire_comment_count": desire_count,
                "desire_ratio": _round(desire_ratio),
                "category_counts": dict(sorted(category_counts.items())),
                "examples": [
                    {"category": comment.category, "excerpt": _excerpt(comment.text), "likes": comment.like_count}
                    for comment in evidence
                ],
            },
            "support_videos": [
                {
                    "video_id": video.video_id,
                    "url": f"https://www.youtube.com/watch?v={video.video_id}",
                    "title": _excerpt(video.title, 160),
                    "channel": _excerpt(video.channel_title, 80),
                    "published_at": video.published_at.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "duration_seconds": video.duration_seconds,
                    "views": video.view_count,
                    "views_per_day": _round(video.views_per_day(now), 2),
                    "engagement_rate": _round(video.engagement_rate()),
                    "audience_desire_comment_count": self._video_desire_count(video),
                    "query_ids": sorted(self._motif_query_ids(video, motif_id)),
                    "noise_flags": sorted(self._combined_noise_flags(video, motif_id)),
                }
                for video in support
            ],
            "noise_flags": [
                {"flag": flag, "video_count": count}
                for flag, count in sorted(all_noise.items())
            ],
        }

        reasons: list[str] = []
        if len(support) < int(scoring["minimum_support_videos"]):
            reasons.append(f"合格支撑视频不足 {int(scoring['minimum_support_videos'])} 条")
        if distinct_queries < int(scoring["minimum_distinct_queries"]):
            reasons.append(f"头部代表视频覆盖查询不足 {int(scoring['minimum_distinct_queries'])} 组")
        if multi_query_support_videos < int(scoring["minimum_multi_query_support_videos"]):
            reasons.append(
                f"头部代表视频中跨查询重复命中不足 {int(scoring['minimum_multi_query_support_videos'])} 条"
            )
        if desire_count < int(scoring["minimum_desire_comments"]):
            reasons.append(f"愿望型评论证据不足 {int(scoring['minimum_desire_comments'])} 条")
        if score < float(scoring["minimum_candidate_score"]):
            reasons.append(f"综合分低于 {float(scoring['minimum_candidate_score']):.2f}")
        return result, reasons


def write_snapshot(
    snapshot: dict[str, Any],
    path: str | Path,
    *,
    api_key: str | None = None,
) -> Path:
    target = Path(path)
    run_status = snapshot.get("run_status", {})
    if run_status.get("status") == "failed":
        fatal = run_status.get("fatal_error") or {}
        message = fatal.get("message", "采集失败；不得写入诊断快照。")
        raise CollectionFailedError(redact_sensitive_text(message, (api_key or "",)))
    if target.exists():
        raise FileExistsError(f"诊断快照已存在：{target}")
    assert_no_secret_material(snapshot, api_key)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle_fd, temporary_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(handle_fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(snapshot, handle, ensure_ascii=False, indent=2, sort_keys=False)
            handle.write("\n")
        os.replace(temporary_name, target)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    return target
