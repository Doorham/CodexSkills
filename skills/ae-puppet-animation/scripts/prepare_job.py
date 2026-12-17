#!/usr/bin/env python3
"""Prepare an AE JSX job on disk. This program never starts or controls AE.

The wrapper checks the already-open project before evaluating the payload.
Its completed status means only that $.evalFile returned without throwing;
task-specific logs, saves, renders and visual acceptance remain separate.
Source must be UTF-8 JSX; relative #include directives are rejected because
copying a source file changes their base directory. No source/project edits.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import ntpath
from pathlib import Path
import re
import sys
import uuid


EXIT_GUARD = "app.exitAfterLaunchAndEval=false;"


def ascii_js(text: str) -> str:
    """Preserve ASCII; encode every other character as UTF-16 JS escapes."""
    parts: list[str] = []
    for character in text:
        code = ord(character)
        if code < 128:
            parts.append(character)
        elif code <= 0xFFFF:
            parts.append(f"\\u{code:04x}")
        else:
            code -= 0x10000
            parts.append(f"\\u{0xD800 + (code >> 10):04x}\\u{0xDC00 + (code & 0x3FF):04x}")
    return "".join(parts)


def js_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=True)


def existing_file(value: str, extension: str, label: str) -> Path:
    path = Path(value).absolute() # Keep mapped-drive spelling used by the AE session.
    if not path.is_file():
        raise ValueError(f"{label} is not a file: {path}")
    if path.suffix.lower() != extension:
        raise ValueError(f"{label} must have the {extension} extension")
    return path


def validate_includes(source: str) -> None:
    # Lines inside block comments may be rejected conservatively. This helper
    # does not pretend to be a complete ExtendScript preprocessor/parser.
    for match in re.finditer(r"^[ \t]*#include\b([^\r\n]*)", source, re.MULTILINE):
        tail = match.group(1).strip()
        parsed = re.match(r'''^(?:"([^"\r\n]+)"|'([^'\r\n]+)'|<([^>\r\n]+)>)''', tail)
        if not parsed:
            raise ValueError("unrecognized #include; use a self-contained JSX source")
        include_path = next(group for group in parsed.groups() if group is not None)
        drive, rest = ntpath.splitdrive(include_path)
        windows_absolute = bool(drive) and rest.startswith(("\\", "/"))
        if not windows_absolute:
            raise ValueError(f"relative #include is not supported: {include_path}")


def make_wrapper(project: Path, payload: Path, status: Path) -> str:
    template = Path(__file__).with_name("job-wrapper.jsx").read_text(encoding="utf-8")
    values = {"PROJECT": str(project), "PAYLOAD": str(payload),
              "ROOT": str(status.parent), "JOB_ID": status.parent.name}
    return ascii_js(re.sub(r"@@(PROJECT|PAYLOAD|ROOT|JOB_ID)@@",
                          lambda m: js_string(values[m[1]]), template))



def prepare(script_value: str, project_value: str, out_value: str) -> Path:
    # Finish all input validation before creating the output root or job.
    source_path = existing_file(script_value, ".jsx", "script")
    project_path = existing_file(project_value, ".aep", "project")
    out_dir = Path(out_value)
    if not out_dir.is_absolute():
        raise ValueError("out-dir must be an absolute ASCII path")
    str(out_dir).encode("ascii")
    out_dir = out_dir.resolve(strict=False)
    str(out_dir).encode("ascii")
    if out_dir.exists() and not out_dir.is_dir():
        raise ValueError("out-dir exists but is not a directory")
    raw_source = source_path.read_bytes()
    source = raw_source.decode("utf-8-sig")
    if not source.strip():
        raise ValueError("script is empty")
    validate_includes(source)
    payload_text = EXIT_GUARD + "\n" + ascii_js(source)
    payload_bytes = payload_text.encode("ascii")
    job_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex
    job_dir = out_dir / job_id
    payload_path = job_dir / "payload.jsx"
    wrapper_path = job_dir / "wrapper.jsx"
    status_path = job_dir / "status.txt"
    manifest_path = job_dir / "manifest.json"
    wrapper_bytes = make_wrapper(project_path, payload_path, status_path).encode("ascii")
    manifest = {
        "schema_version": 2,
        "job_id": job_id,
        "events_dir": str(job_dir / "events"),
        "job_dir": str(job_dir),
        "wrapper": str(wrapper_path),
        "payload": str(payload_path),
        "status_file": str(status_path),
        "source": str(source_path),
        "project": str(project_path),
        "sha256": {
            "source": hashlib.sha256(raw_source).hexdigest(),
            "payload": hashlib.sha256(payload_bytes).hexdigest(),
            "wrapper": hashlib.sha256(wrapper_bytes).hexdigest(),
        },
        "status_contract": "immutable events are authoritative; completed means payload returned and declared artifacts exist, not visual acceptance",
    }
    job_dir.mkdir(parents=True, exist_ok=False)
    (job_dir / "events").mkdir()
    payload_path.write_bytes(payload_bytes)
    wrapper_path.write_bytes(wrapper_bytes)
    status_path.write_text("status=prepared\nmessage=Files prepared; AE has not been invoked\nline=\n", encoding="ascii")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=True, indent=2) + "\n", encoding="ascii")
    return manifest_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", required=True, help="Existing self-contained UTF-8 .jsx")
    parser.add_argument("--project", required=True, help="Existing expected .aep; never opened by this helper")
    parser.add_argument("--out-dir", required=True, help="Absolute ASCII output directory")
    args = parser.parse_args(argv)
    try:
        manifest = prepare(args.script, args.project, args.out_dir)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"prepare_job: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"manifest": str(manifest)}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
