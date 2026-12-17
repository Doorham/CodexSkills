from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .config import assert_no_secret_material, redact_sensitive_text


STATE_SCHEMA_VERSION = "1.0"
ATTEMPT_STATUSES = {"never_run", "success", "partial", "failed"}
SHANGHAI = timezone(timedelta(hours=8), name="Asia/Shanghai")


class CurrentStateError(ValueError):
    """Raised when current.json is malformed or cannot safely be updated."""


def local_runtime_directory() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app_data:
        base = Path(local_app_data)
    elif os.name == "nt":
        base = Path.home() / "AppData" / "Local"
    else:
        base = Path(os.environ.get("XDG_STATE_HOME", "").strip() or Path.home() / ".local" / "state")
    return base / "RestLife" / "audience-interest-radar"


def default_current_state_path() -> Path:
    return local_runtime_directory() / "current.json"


def utc_timestamp(now: datetime | None = None) -> str:
    value = now or datetime.now(timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    normalized = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed


def empty_current_state() -> dict[str, Any]:
    return {
        "state_schema_version": STATE_SCHEMA_VERSION,
        "last_attempt": {
            "status": "never_run",
            "attempted_at": None,
            "error_summary": None,
            "source": None,
        },
        "current_snapshot": None,
    }


def _validate_snapshot(snapshot: Any) -> None:
    if not isinstance(snapshot, dict):
        raise CurrentStateError("current_snapshot 必须是对象或 null")
    run_status = snapshot.get("run_status")
    if not isinstance(run_status, dict) or run_status.get("status") not in {"success", "partial"}:
        raise CurrentStateError("current_snapshot 只能保存最近一次 success／partial 快照")
    output_contract = snapshot.get("output_contract")
    if not isinstance(output_contract, dict):
        raise CurrentStateError("current_snapshot 缺少 output_contract")
    if output_contract.get("content_type") != "audience_desire_motif_candidates":
        raise CurrentStateError("current_snapshot 的 content_type 不受支持")


def _snapshot_structure_usable(snapshot: dict[str, Any]) -> bool:
    run_stats = snapshot.get("run_stats")
    segments = snapshot.get("segments")
    if not isinstance(run_stats, dict) or not isinstance(segments, dict):
        return False
    if not isinstance(run_stats.get("completed_query_count"), int):
        return False
    if run_stats["completed_query_count"] <= 0:
        return False
    for segment_name in ("long_video", "short_video"):
        segment = segments.get(segment_name)
        if not isinstance(segment, dict):
            return False
        if not isinstance(segment.get("candidates"), list):
            return False
        if not isinstance(segment.get("rejected_candidates"), list):
            return False
    return True


def validate_current_state(state: Any) -> dict[str, Any]:
    if not isinstance(state, dict):
        raise CurrentStateError("current.json 顶层必须是对象")
    if state.get("state_schema_version") != STATE_SCHEMA_VERSION:
        raise CurrentStateError("current.json state_schema_version 不受支持")
    attempt = state.get("last_attempt")
    if not isinstance(attempt, dict) or attempt.get("status") not in ATTEMPT_STATUSES:
        raise CurrentStateError("current.json last_attempt 无效")
    if "attempted_at" not in attempt or "error_summary" not in attempt:
        raise CurrentStateError("current.json last_attempt 字段不完整")
    snapshot = state.get("current_snapshot")
    if snapshot is not None:
        _validate_snapshot(snapshot)
    return state


def refresh_decision(
    state: dict[str, Any], *, request_now: datetime | None = None
) -> dict[str, Any]:
    """Return the deterministic same-day refresh decision without any network access."""
    validate_current_state(state)
    now = request_now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise CurrentStateError("request_now 必须包含时区")
    request_date = now.astimezone(SHANGHAI).date()

    snapshot = state["current_snapshot"]
    if snapshot is not None and _snapshot_structure_usable(snapshot):
        generated_at = _parse_timestamp(snapshot.get("generated_at"))
        if generated_at is not None and generated_at.astimezone(SHANGHAI).date() == request_date:
            return {
                "should_refresh": False,
                "reason": "current_snapshot_today",
                "request_date": request_date.isoformat(),
            }

    attempt = state["last_attempt"]
    attempted_at = _parse_timestamp(attempt.get("attempted_at"))
    if (
        attempt.get("status") in {"success", "partial", "failed"}
        and attempted_at is not None
        and attempted_at.astimezone(SHANGHAI).date() == request_date
    ):
        return {
            "should_refresh": False,
            "reason": "already_attempted_today",
            "request_date": request_date.isoformat(),
        }

    return {
        "should_refresh": True,
        "reason": "no_attempt_today",
        "request_date": request_date.isoformat(),
    }


def _atomic_write_json(payload: dict[str, Any], target: Path, api_key: str | None = None) -> Path:
    assert_no_secret_material(payload, api_key)
    target.parent.mkdir(parents=True, exist_ok=True)
    handle_fd, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
    )
    try:
        with os.fdopen(handle_fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, target)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    return target


def load_current_state(path: str | Path) -> dict[str, Any]:
    target = Path(path)
    try:
        state = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CurrentStateError(f"current.json 不存在：{target}") from exc
    except json.JSONDecodeError as exc:
        raise CurrentStateError(f"current.json 无法解析：{exc.msg}") from exc
    return validate_current_state(state)


def ensure_current_state(path: str | Path, *, api_key: str | None = None) -> dict[str, Any]:
    target = Path(path)
    if not target.exists():
        _atomic_write_json(empty_current_state(), target, api_key)
    return load_current_state(target)


def update_current_state(
    path: str | Path,
    *,
    status: str,
    attempted_at: str,
    snapshot: dict[str, Any] | None = None,
    error_summary: object | None = None,
    source: str = "collection",
    api_key: str | None = None,
) -> Path:
    if status not in {"success", "partial", "failed"}:
        raise CurrentStateError(f"不支持的尝试状态：{status}")
    target = Path(path)
    previous = ensure_current_state(target, api_key=api_key)
    current_snapshot = previous["current_snapshot"]
    if status in {"success", "partial"}:
        if snapshot is None:
            raise CurrentStateError(f"{status} 更新必须包含完整快照")
        _validate_snapshot(snapshot)
        if snapshot["run_status"]["status"] != status:
            raise CurrentStateError("尝试状态与快照 run_status 不一致")
        current_snapshot = snapshot
    safe_error = None
    if error_summary is not None:
        safe_error = redact_sensitive_text(error_summary, (api_key or "",))
    state = {
        "state_schema_version": STATE_SCHEMA_VERSION,
        "last_attempt": {
            "status": status,
            "attempted_at": attempted_at,
            "error_summary": safe_error,
            "source": source,
        },
        "current_snapshot": current_snapshot,
    }
    validate_current_state(state)
    return _atomic_write_json(state, target, api_key)


def migrate_snapshot_to_current(
    snapshot_path: str | Path,
    state_path: str | Path,
    *,
    api_key: str | None = None,
) -> Path:
    source_path = Path(snapshot_path)
    snapshot = json.loads(source_path.read_text(encoding="utf-8"))
    _validate_snapshot(snapshot)
    return update_current_state(
        state_path,
        status=snapshot["run_status"]["status"],
        attempted_at=str(snapshot.get("generated_at") or utc_timestamp()),
        snapshot=snapshot,
        error_summary=None,
        source=f"history_migration:{source_path.name}",
        api_key=api_key,
    )
