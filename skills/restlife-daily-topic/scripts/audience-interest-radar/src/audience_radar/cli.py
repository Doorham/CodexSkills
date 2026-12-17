from __future__ import annotations

import argparse
import getpass
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from .collection_lock import CollectionLockBusyError, acquire_collection_lock
from .config import ConfigError, load_config, redact_sensitive_text
from .pipeline import AudienceInterestPipeline, CollectionFailedError, write_snapshot
from .state import (
    CurrentStateError,
    default_current_state_path,
    ensure_current_state,
    update_current_state,
    utc_timestamp,
)
from .youtube_api import YouTubeAPIError, YouTubeDataAPI


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="audience-interest-radar",
        description="从 YouTube Data API 生成观众欲望母题候选快照；不会生成 RestLife 今日主题。",
    )
    parser.add_argument("--config", required=True, help="JSON 配置文件路径")
    parser.add_argument(
        "--state-file",
        default=None,
        help="每机唯一生产状态文件；默认位于 LOCALAPPDATA/RestLife/audience-interest-radar/current.json",
    )
    parser.add_argument("--output", help="可选诊断快照路径；不参与正式生产读取")
    parser.add_argument("--prompt-key", action="store_true", help="不使用环境变量，改为终端隐藏输入 API 密钥")
    parser.add_argument("--validate-config", action="store_true", help="只验证配置，不访问网络、不要求密钥")
    return parser


def _read_api_key(prompt_key: bool) -> str:
    if prompt_key:
        return getpass.getpass("YouTube Data API key（仅驻留内存，不回显）：").strip()
    return os.environ.get("YOUTUBE_API_KEY", "").strip()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    api_key = ""
    state_path = Path(args.state_file) if args.state_file else default_current_state_path()
    attempted_at = utc_timestamp()
    collection_lock = None
    if not args.validate_config:
        try:
            collection_lock = acquire_collection_lock(state_path)
        except CollectionLockBusyError:
            print(
                "错误：另一采集进程正在运行；本次未启动，current 状态未修改。",
                file=sys.stderr,
            )
            return 4
    try:
        if not args.validate_config:
            ensure_current_state(state_path)
        config = load_config(args.config)
        if args.validate_config:
            print(f"配置有效：{len(config['queries'])} 组查询；未访问网络。")
            return 0

        api_key = _read_api_key(args.prompt_key)
        if not api_key:
            message = "未取得 API 密钥：请设置 YOUTUBE_API_KEY，或显式使用 --prompt-key"
            update_current_state(
                state_path,
                status="failed",
                attempted_at=attempted_at,
                error_summary=message,
                api_key=api_key,
            )
            print(f"错误：{message}；current_snapshot 保持不变。", file=sys.stderr)
            return 2

        provider = YouTubeDataAPI(
            api_key,
            timeout_seconds=float(config["collection"]["request_timeout_seconds"]),
            request_pause_seconds=float(config["collection"]["request_pause_seconds"]),
        )
        snapshot = AudienceInterestPipeline(config).run(provider, now=datetime.now(timezone.utc))
        status = snapshot["run_status"]["status"]
        if status == "failed":
            stats = snapshot["run_stats"]
            fatal = snapshot["run_status"].get("fatal_error") or {}
            message = fatal.get("message", "采集失败；不得替换 current_snapshot。")
            update_current_state(
                state_path,
                status="failed",
                attempted_at=str(snapshot.get("generated_at") or attempted_at),
                error_summary=message,
                api_key=api_key,
            )
            print(
                f"错误：{message} 查询 {stats['completed_query_count']}/{stats['configured_query_count']}；"
                "已记录失败尝试，current_snapshot 保持不变。",
                file=sys.stderr,
            )
            return 3
        saved = update_current_state(
            state_path,
            status=status,
            attempted_at=str(snapshot.get("generated_at") or attempted_at),
            snapshot=snapshot,
            error_summary=(
                f"部分完成：查询失败 {len(snapshot['run_stats']['search_failures'])}，"
                f"评论失败 {len(snapshot['run_stats']['comment_failures'])}"
                if status == "partial"
                else None
            ),
            api_key=api_key,
        )
        diagnostic = None
        if args.output:
            diagnostic = write_snapshot(snapshot, Path(args.output), api_key=api_key)
        stats = snapshot["run_stats"]
        print(
            f"当前生产状态已更新：{saved.resolve()}\n"
            f"运行状态：{status}；"
            f"查询 {stats['completed_query_count']}/{stats['configured_query_count']}；"
            f"独立视频 {stats['unique_video_count']}；公开评论 {stats['public_comment_count']}。"
        )
        if diagnostic is not None:
            print(f"诊断快照已保存：{diagnostic.resolve()}")
        return 0
    except (CollectionFailedError, ConfigError, CurrentStateError, YouTubeAPIError, OSError, ValueError) as exc:
        safe_error = redact_sensitive_text(exc, (api_key,))
        if not args.validate_config:
            try:
                update_current_state(
                    state_path,
                    status="failed",
                    attempted_at=attempted_at,
                    error_summary=safe_error,
                    api_key=api_key,
                )
            except (CurrentStateError, OSError, ValueError):
                pass
        print(f"错误：{safe_error}", file=sys.stderr)
        return 2
    finally:
        if collection_lock is not None:
            collection_lock.release()
