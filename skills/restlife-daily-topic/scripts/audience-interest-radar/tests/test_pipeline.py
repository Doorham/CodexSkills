from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from audience_radar.pipeline import AudienceInterestPipeline, CollectionFailedError, write_snapshot
from audience_radar.models import CommentRecord

from helpers import AllFailProvider, FixtureProvider, PartialFailProvider, load_example_config


class ZeroDesireProvider(FixtureProvider):
    def comments(self, video_id: str, *, max_comments: int) -> list[CommentRecord]:
        return [CommentRecord(text="Beautiful video and lovely colors", like_count=5)]


class PipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = load_example_config()
        self.snapshot = AudienceInterestPipeline(self.config).run(
            FixtureProvider(),
            now=datetime(2026, 8, 27, 8, 0, tzinfo=timezone.utc),
        )

    def test_output_is_candidates_only_and_segments_are_separate(self) -> None:
        self.assertTrue(self.snapshot["output_contract"]["does_not_generate_daily_topic"])
        self.assertEqual(set(self.snapshot["segments"]), {"long_video", "short_video"})
        long_ids = {item["motif_id"] for item in self.snapshot["segments"]["long_video"]["candidates"]}
        short_ids = {item["motif_id"] for item in self.snapshot["segments"]["short_video"]["candidates"]}
        self.assertIn("authentic-offgrid-home", long_ids)
        self.assertIn("productive-family-garden", short_ids)

    def test_high_view_noise_does_not_become_candidate(self) -> None:
        long_candidates = self.snapshot["segments"]["long_video"]["candidates"]
        supported_ids = {
            video["video_id"]
            for candidate in long_candidates
            for video in candidate["support_videos"]
        }
        self.assertNotIn("offgrid-ai", supported_ids)
        self.assertNotIn("cars-noise", supported_ids)
        self.assertNotIn("ambient-noise", supported_ids)
        self.assertNotIn("garden-tool", supported_ids)
        self.assertNotIn("rural-story", supported_ids)
        self.assertNotIn("rural-nomad", supported_ids)

    def test_score_components_and_comment_evidence_are_preserved(self) -> None:
        candidate = next(
            item
            for item in self.snapshot["segments"]["long_video"]["candidates"]
            if item["motif_id"] == "authentic-offgrid-home"
        )
        self.assertEqual(
            set(candidate["score_components"]),
            {
                "view_velocity",
                "engagement_rate",
                "desire_comment_ratio",
                "cross_query_support",
                "recency",
                "noise_penalty",
            },
        )
        categories = candidate["desire_comment_evidence"]["category_counts"]
        self.assertGreater(categories["desire_own_or_live"], 0)
        self.assertGreater(categories["desire_copy_lifestyle"], 0)

    def test_cross_query_evidence_requires_repeated_video_hits(self) -> None:
        candidate = next(
            item
            for item in self.snapshot["segments"]["long_video"]["candidates"]
            if item["motif_id"] == "authentic-offgrid-home"
        )
        evidence = candidate["score_components"]["cross_query_support"]
        self.assertEqual(evidence["representative_distinct_queries"], 3)
        self.assertEqual(evidence["multi_query_support_video_count"], 1)
        self.assertLess(evidence["normalized"], evidence["representative_coverage"])
        self.assertLess(evidence["normalized"], 1.0)

    def test_zero_desire_comments_forces_rejection(self) -> None:
        snapshot = AudienceInterestPipeline(self.config).run(
            ZeroDesireProvider(),
            now=datetime(2026, 8, 27, 8, 0, tzinfo=timezone.utc),
        )
        rejected = next(
            item
            for item in snapshot["segments"]["long_video"]["rejected_candidates"]
            if item["motif_id"] == "authentic-offgrid-home"
        )
        self.assertTrue(any("愿望型评论证据不足" in reason for reason in rejected["reasons"]))

    def test_motif_context_noise_never_enters_support_videos(self) -> None:
        supported_ids = {
            video["video_id"]
            for segment in self.snapshot["segments"].values()
            for candidate in segment["candidates"]
            for video in candidate["support_videos"]
        }
        self.assertTrue({"garden-tool", "rural-story", "rural-nomad"}.isdisjoint(supported_ids))

    def test_diagnostic_snapshot_write_is_atomic_and_refuses_existing_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "snapshot.json"
            write_snapshot(self.snapshot, path, api_key="not-in-snapshot")
            loaded = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["schema_version"], "0.1")
            with self.assertRaises(FileExistsError):
                write_snapshot(self.snapshot, path)

    def test_all_query_failure_is_fatal_and_cannot_be_written(self) -> None:
        secret = "unit-test-secret-sentinel"
        snapshot = AudienceInterestPipeline(self.config).run(
            AllFailProvider(secret),
            now=datetime(2026, 8, 27, 8, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(snapshot["run_status"]["status"], "failed")
        self.assertEqual(snapshot["run_stats"]["completed_query_count"], 0)
        self.assertEqual(snapshot["run_status"]["fatal_error"]["code"], "all_queries_failed")
        serialized = json.dumps(snapshot, ensure_ascii=False)
        self.assertNotIn(secret, serialized)
        self.assertNotIn("key=", serialized.lower())
        self.assertNotIn("googleapis.com", serialized.lower())
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "must-not-exist.json"
            with self.assertRaises(CollectionFailedError):
                write_snapshot(snapshot, path, api_key=secret)
            self.assertFalse(path.exists())

    def test_partial_success_is_saved_with_explicit_status(self) -> None:
        snapshot = AudienceInterestPipeline(self.config).run(
            PartialFailProvider(),
            now=datetime(2026, 8, 27, 8, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(snapshot["run_status"]["status"], "partial")
        self.assertIsNone(snapshot["run_status"]["fatal_error"])
        self.assertEqual(snapshot["run_stats"]["completed_query_count"], 23)
        self.assertEqual(len(snapshot["run_stats"]["search_failures"]), 1)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "partial.json"
            write_snapshot(snapshot, path)
            self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
