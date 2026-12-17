from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from audience_radar.cli import build_parser, main
from audience_radar.collection_lock import acquire_collection_lock
from audience_radar.state import default_current_state_path, ensure_current_state

from helpers import AllFailProvider, PartialFailProvider, ROOT


class CLITests(unittest.TestCase):
    def test_default_cli_targets_machine_local_current_json(self) -> None:
        args = build_parser().parse_args(["--config", str(ROOT / "config.example.json")])
        self.assertIsNone(args.state_file)
        self.assertTrue(str(default_current_state_path()).endswith("RestLife\\audience-interest-radar\\current.json"))
        self.assertIsNone(args.output)

    def test_all_query_failure_records_failed_attempt_without_replacing_snapshot_or_secret_leak(self) -> None:
        secret = "unit-test-secret-sentinel"
        stdout = io.StringIO()
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch.dict(os.environ, {"YOUTUBE_API_KEY": secret}, clear=False),
                patch("audience_radar.cli.YouTubeDataAPI", return_value=AllFailProvider(secret)),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                exit_code = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(Path(temp_dir) / "current.json"),
                    ]
                )
            self.assertNotEqual(exit_code, 0)
            state = json.loads((Path(temp_dir) / "current.json").read_text(encoding="utf-8"))
            self.assertEqual(state["last_attempt"]["status"], "failed")
            self.assertIsNone(state["current_snapshot"])

        output = stdout.getvalue() + stderr.getvalue()
        self.assertNotIn("当前生产状态已更新", output)
        self.assertIn("current_snapshot 保持不变", output)
        self.assertNotIn(secret, output)
        self.assertNotIn("key=", output.lower())
        self.assertNotIn("googleapis.com", output.lower())

    def test_partial_success_writes_partial_snapshot_and_returns_zero(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch.dict(os.environ, {"YOUTUBE_API_KEY": "unit-test-secret-sentinel"}, clear=False),
                patch("audience_radar.cli.YouTubeDataAPI", return_value=PartialFailProvider()),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                exit_code = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(Path(temp_dir) / "current.json"),
                    ]
                )
            self.assertEqual(exit_code, 0)
            state = json.loads((Path(temp_dir) / "current.json").read_text(encoding="utf-8"))
            self.assertEqual(state["last_attempt"]["status"], "partial")
            snapshot = state["current_snapshot"]
            self.assertEqual(snapshot["run_status"]["status"], "partial")
            self.assertEqual(snapshot["run_stats"]["completed_query_count"], 23)

        self.assertIn("运行状态：partial", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_missing_key_still_creates_current_state_and_records_failure(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "current.json"
            with (
                patch.dict(os.environ, {}, clear=True),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                exit_code = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(state_path),
                    ]
                )
            self.assertNotEqual(exit_code, 0)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["last_attempt"]["status"], "failed")
            self.assertIsNone(state["current_snapshot"])
        self.assertIn("未取得 API 密钥", stderr.getvalue())

    def test_busy_collection_lock_skips_pipeline_and_preserves_state_then_releases(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "current.json"
            ensure_current_state(state_path)
            before = state_path.read_bytes()
            with (
                acquire_collection_lock(state_path),
                patch.dict(os.environ, {"YOUTUBE_API_KEY": "unit-test-secret-sentinel"}, clear=False),
                patch("audience_radar.cli.YouTubeDataAPI") as provider_constructor,
                patch("audience_radar.cli.AudienceInterestPipeline") as pipeline_constructor,
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                busy_exit = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(state_path),
                    ]
                )
            self.assertEqual(busy_exit, 4)
            provider_constructor.assert_not_called()
            pipeline_constructor.assert_not_called()
            self.assertEqual(state_path.read_bytes(), before)

            with (
                patch.dict(os.environ, {"YOUTUBE_API_KEY": "unit-test-secret-sentinel"}, clear=False),
                patch("audience_radar.cli.YouTubeDataAPI", return_value=PartialFailProvider()),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                released_exit = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(state_path),
                    ]
                )
            self.assertEqual(released_exit, 0)
            updated = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(updated["last_attempt"]["status"], "partial")
            self.assertEqual(updated["current_snapshot"]["run_status"]["status"], "partial")

        self.assertIn("另一采集进程正在运行", stderr.getvalue())

    def test_validate_config_does_not_compete_for_collection_lock(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "current.json"
            with (
                acquire_collection_lock(state_path),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                exit_code = main(
                    [
                        "--config",
                        str(ROOT / "config.example.json"),
                        "--state-file",
                        str(state_path),
                        "--validate-config",
                    ]
                )
            self.assertEqual(exit_code, 0)
            self.assertFalse(state_path.exists())
        self.assertIn("未访问网络", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
