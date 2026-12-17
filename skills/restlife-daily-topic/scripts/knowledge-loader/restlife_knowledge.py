from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TextIO


SCHEMA_VERSION = 1
DEFAULT_KB_ROOT = os.getenv("RESTLIFE_KB_ROOT") or str(Path.home() / "RestLife")
STAGE_FILES: dict[int, tuple[str, ...]] = {
    1: (
        "application/daily-topic-planning.md",
        "core/invariants.md",
        "visual-language/drift-boundaries.md",
    ),
    2: (
        "visual-language/scene-grammar.md",
        "visual-language/cinematic-narrative.md",
        "application/evaluation-rubric.md",
    ),
}


class RuntimeConfigError(RuntimeError):
    pass


def _local_appdata() -> Path:
    configured = os.environ.get("LOCALAPPDATA", "").strip()
    if configured:
        return Path(configured)
    return Path.home() / "AppData" / "Local"


def default_runtime_root() -> Path:
    return _local_appdata() / "RestLife" / "restlife-daily-topic"


def default_runtime_path() -> Path:
    return default_runtime_root() / "runtime.json"


def default_receipt_path() -> Path:
    return default_runtime_root() / "knowledge-load.json"


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def ensure_runtime_config(path: Path | None = None) -> tuple[Path, bool]:
    runtime_path = path or default_runtime_path()
    if runtime_path.exists():
        return runtime_path, False
    payload = {"schema_version": SCHEMA_VERSION, "kb_root": DEFAULT_KB_ROOT}
    _atomic_write_json(runtime_path, payload)
    return runtime_path, True


def load_runtime_config(path: Path | None = None) -> tuple[Path, dict[str, Any]]:
    runtime_path, _ = ensure_runtime_config(path)
    try:
        payload = json.loads(runtime_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeConfigError(f"runtime.json 无法读取或解析：{exc}") from exc
    if not isinstance(payload, dict):
        raise RuntimeConfigError("runtime.json 顶层必须是 JSON 对象。")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise RuntimeConfigError(
            f"runtime.json schema_version 必须为 {SCHEMA_VERSION}。"
        )
    kb_root = payload.get("kb_root")
    if not isinstance(kb_root, str) or not kb_root.strip():
        raise RuntimeConfigError("runtime.json kb_root 必须是非空路径字符串。")
    return runtime_path, payload


def _read_required_file(path: Path) -> tuple[bytes | None, str | None, int]:
    last_error: OSError | UnicodeError | None = None
    for attempt in (1, 2):
        try:
            resolved = path.resolve(strict=False)
            raw = resolved.read_bytes()
            if not raw or not raw.strip():
                raise OSError("文件为空")
            raw.decode("utf-8-sig")
            return raw, None, attempt
        except (OSError, UnicodeError) as exc:
            last_error = exc
    assert last_error is not None
    return None, str(last_error), 2


def _failed_receipt(
    stage: int, runtime_path: Path, receipt_path: Path, error: str
) -> dict[str, Any]:
    receipt = {
        "schema_version": SCHEMA_VERSION,
        "recorded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "stage": stage,
        "status": "failed",
        "kb_root": None,
        "loaded_files": [],
        "missing_files": [],
        "failed_files": [
            {"path": str(runtime_path), "error": error, "attempts": 1}
        ],
        "fallback_used": False,
    }
    _atomic_write_json(receipt_path, receipt)
    return receipt


def load_stage(
    stage: int,
    runtime_path: Path | None = None,
    receipt_path: Path | None = None,
) -> tuple[dict[str, Any], dict[str, str]]:
    if stage not in STAGE_FILES:
        raise ValueError(f"不支持的 stage：{stage}")
    effective_runtime = runtime_path or default_runtime_path()
    effective_receipt = receipt_path or default_receipt_path()
    try:
        _, runtime = load_runtime_config(effective_runtime)
    except RuntimeConfigError as exc:
        return _failed_receipt(stage, effective_runtime, effective_receipt, str(exc)), {}

    kb_root = Path(runtime["kb_root"].strip())
    loaded_files: list[dict[str, Any]] = []
    missing_files: list[str] = []
    failed_files: list[dict[str, Any]] = []
    contents: dict[str, str] = {}

    for relative in STAGE_FILES[stage]:
        native_relative = Path(*relative.split("/"))
        candidate = kb_root / native_relative
        raw, error, attempts = _read_required_file(candidate)
        if raw is not None:
            loaded_files.append(
                {
                    "path": relative,
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest().upper(),
                }
            )
            contents[relative] = raw.decode("utf-8-sig")
        else:
            if not candidate.exists():
                missing_files.append(relative)
            failed_files.append(
                {"path": relative, "error": error or "未知读取错误", "attempts": attempts}
            )

    if len(loaded_files) == len(STAGE_FILES[stage]):
        status = "success"
    elif loaded_files:
        status = "partial"
    else:
        status = "failed"

    receipt = {
        "schema_version": SCHEMA_VERSION,
        "recorded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "stage": stage,
        "status": status,
        "kb_root": str(kb_root),
        "loaded_files": loaded_files,
        "missing_files": missing_files,
        "failed_files": failed_files,
        "fallback_used": False,
    }
    _atomic_write_json(effective_receipt, receipt)
    return receipt, contents


def emit_stage(
    receipt: dict[str, Any],
    contents: dict[str, str],
    part: int,
    stream: TextIO,
) -> None:
    stage = int(receipt["stage"])
    required = STAGE_FILES[stage]
    selected = required if part == 0 else (required[part - 1],)
    stream.write(
        f"RESTLIFE_KNOWLEDGE_LOAD stage={stage} status={receipt['status']} "
        f"fallback_used={str(receipt['fallback_used']).lower()}\n"
    )
    stream.write(f"KB_ROOT {receipt['kb_root']}\n")
    for relative in selected:
        if relative in contents:
            stream.write(f"===== BEGIN RESTLIFE KB {relative} =====\n")
            stream.write(contents[relative])
            if not contents[relative].endswith("\n"):
                stream.write("\n")
            stream.write(f"===== END RESTLIFE KB {relative} =====\n")
        else:
            stream.write(f"===== UNAVAILABLE RESTLIFE KB {relative} =====\n")
    stream.write("KNOWLEDGE_LOAD_RECEIPT\n")
    stream.write(json.dumps(receipt, ensure_ascii=False, indent=2))
    stream.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Load required RestLife knowledge files.")
    parser.add_argument("--stage", type=int, choices=sorted(STAGE_FILES), required=True)
    parser.add_argument("--part", type=int, default=0)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--receipt", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    part_count = len(STAGE_FILES[args.stage])
    if args.part < 0 or args.part > part_count:
        print(f"--part 必须为 0 到 {part_count}。", file=sys.stderr)
        return 64
    receipt, contents = load_stage(args.stage, args.runtime, args.receipt)
    emit_stage(receipt, contents, args.part, sys.stdout)
    return {"success": 0, "partial": 2, "failed": 3}[receipt["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
