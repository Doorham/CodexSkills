from __future__ import annotations

import json
import os
import tempfile
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from audience_radar.pipeline import AudienceInterestPipeline
from audience_radar.state import (
    ensure_current_state,
    load_current_state,
    migrate_snapshot_to_current,
    refresh_decision,
    update_current_state,
)

from helpers import FixtureProvider, PartialFailProvider, load_example_config


class CurrentStateTests(unittest.TestCase):
    def setUp(self) -> None:
        config = load_example_config()
        pipeline = AudienceInterestPipeline(config)
        now = datetime(2026, 8, 27, 8, 0, tzinfo=timezone.utc)
        self.success = pipeline.run(FixtureProvider(), now=now)
        self.partial = pipeline.run(PartialFailProvider(), now=now)

    def test_missing_file_is_created_as_valid_never_run_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            state = ensure_current_state(path)
            self.assertTrue(path.exists())
            self.assertEqual(state["state_schema_version"], "1.0")
            self.assertEqual(state["last_attempt"]["status"], "never_run")
            self.assertIsNone(state["current_snapshot"])
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), state)

    def test_success_replaces_current_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="success",
                attempted_at=self.success["generated_at"],
                snapshot=self.success,
            )
            state = load_current_state(path)
            self.assertEqual(state["last_attempt"]["status"], "success")
            self.assertEqual(state["current_snapshot"], self.success)

    def test_partial_replaces_current_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="partial",
                attempted_at=self.partial["generated_at"],
                snapshot=self.partial,
                error_summary="部分查询失败",
            )
            state = load_current_state(path)
            self.assertEqual(state["last_attempt"]["status"], "partial")
            self.assertEqual(state["current_snapshot"], self.partial)

    def test_failed_attempt_preserves_existing_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="success",
                attempted_at=self.success["generated_at"],
                snapshot=self.success,
            )
            update_current_state(
                path,
                status="failed",
                attempted_at="2026-08-29T00:00:00Z",
                error_summary="all queries failed",
            )
            state = load_current_state(path)
            self.assertEqual(state["last_attempt"]["status"], "failed")
            self.assertEqual(state["current_snapshot"], self.success)

    def test_failed_attempt_without_history_keeps_null_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="failed",
                attempted_at="2026-08-29T00:00:00Z",
                error_summary="missing key",
            )
            state = load_current_state(path)
            self.assertEqual(state["last_attempt"]["status"], "failed")
            self.assertIsNone(state["current_snapshot"])

    def test_atomic_replace_exposes_complete_old_and_new_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            ensure_current_state(path)
            real_replace = os.replace
            observed: list[tuple[dict, dict]] = []

            def inspect_then_replace(source: str, target: str | Path) -> None:
                old_state = json.loads(Path(target).read_text(encoding="utf-8"))
                new_state = json.loads(Path(source).read_text(encoding="utf-8"))
                observed.append((old_state, new_state))
                real_replace(source, target)

            with patch("audience_radar.state.os.replace", side_effect=inspect_then_replace):
                update_current_state(
                    path,
                    status="success",
                    attempted_at=self.success["generated_at"],
                    snapshot=self.success,
                )
            self.assertEqual(len(observed), 1)
            self.assertEqual(observed[0][0]["last_attempt"]["status"], "never_run")
            self.assertEqual(observed[0][1]["last_attempt"]["status"], "success")
            self.assertEqual(load_current_state(path)["current_snapshot"], self.success)

    def test_secret_is_redacted_from_failed_attempt(self) -> None:
        secret = "unit-test-secret-sentinel"
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="failed",
                attempted_at="2026-08-29T00:00:00Z",
                error_summary=f"https://googleapis.com/test?key={secret}",
                api_key=secret,
            )
            serialized = path.read_text(encoding="utf-8")
            self.assertNotIn(secret, serialized)
            self.assertNotIn("key=", serialized.lower())

    def test_history_migration_preserves_snapshot_business_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "history.json"
            target = Path(temp_dir) / "current.json"
            source.write_text(json.dumps(self.success, ensure_ascii=False), encoding="utf-8")
            migrate_snapshot_to_current(source, target)
            state = load_current_state(target)
            self.assertEqual(state["current_snapshot"], self.success)
            self.assertEqual(state["last_attempt"]["source"], "history_migration:history.json")

    def test_same_day_success_does_not_refresh(self) -> None:
        same_day = deepcopy(self.success)
        same_day["generated_at"] = "2026-08-29T01:00:00Z"
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="success",
                attempted_at=same_day["generated_at"],
                snapshot=same_day,
            )
            decision = refresh_decision(
                load_current_state(path),
                request_now=datetime(2026, 8, 29, 2, 0, tzinfo=timezone.utc),
            )
            self.assertFalse(decision["should_refresh"])
            self.assertEqual(decision["reason"], "current_snapshot_today")

    def test_same_day_failed_attempt_does_not_loop(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="success",
                attempted_at=self.success["generated_at"],
                snapshot=self.success,
            )
            update_current_state(
                path,
                status="failed",
                attempted_at="2026-08-29T01:00:00Z",
                error_summary="offline failure",
            )
            decision = refresh_decision(
                load_current_state(path),
                request_now=datetime(2026, 8, 29, 2, 0, tzinfo=timezone.utc),
            )
            self.assertFalse(decision["should_refresh"])
            self.assertEqual(decision["reason"], "already_attempted_today")

    def test_cross_day_without_attempt_allows_one_refresh(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            update_current_state(
                path,
                status="success",
                attempted_at=self.success["generated_at"],
                snapshot=self.success,
            )
            decision = refresh_decision(
                load_current_state(path),
                request_now=datetime(2026, 8, 29, 2, 0, tzinfo=timezone.utc),
            )
            self.assertTrue(decision["should_refresh"])
            self.assertEqual(decision["reason"], "no_attempt_today")

    def test_failed_refresh_stops_retry_and_leaves_editor_route(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "current.json"
            state = ensure_current_state(path)
            first = refresh_decision(
                state,
                request_now=datetime(2026, 8, 29, 2, 0, tzinfo=timezone.utc),
            )
            self.assertTrue(first["should_refresh"])
            update_current_state(
                path,
                status="failed",
                attempted_at="2026-08-29T02:00:00Z",
                error_summary="offline failure",
            )
            state = load_current_state(path)
            second = refresh_decision(
                state,
                request_now=datetime(2026, 8, 29, 3, 0, tzinfo=timezone.utc),
            )
            self.assertFalse(second["should_refresh"])
            self.assertEqual(second["reason"], "already_attempted_today")
            self.assertIsNone(state["current_snapshot"])


if __name__ == "__main__":
    unittest.main()
