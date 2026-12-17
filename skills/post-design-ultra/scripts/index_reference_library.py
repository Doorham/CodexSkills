#!/usr/bin/env python3
"""Create a compact, non-content index for the PDU reference library."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


CATALOG = {
    "ppt-master": {
        "license": "MIT",
        "use": ["complete presentation references", "editable layouts", "charts", "tables", "style previews"],
        "validation_status": "public-reference",
    },
    "presenton": {
        "license": "Apache-2.0",
        "use": ["presentation themes", "slot and layout references"],
        "validation_status": "public-reference",
    },
    "shadcn-ui": {
        "license": "MIT",
        "use": ["real interface composition", "interface-like visual language"],
        "validation_status": "public-reference",
    },
    "iconoir": {
        "license": "MIT",
        "use": ["consistent functional icons"],
        "validation_status": "public-reference",
    },
}


def scan_group(path: Path, name: str) -> dict:
    files = [item for item in path.rglob("*") if item.is_file()]
    extensions = Counter((item.suffix.lower() or "[none]") for item in files)
    license_files = [str(item.relative_to(path)) for item in files if item.name.lower().startswith(("license", "notice", "copying"))]
    result = {
        "name": name,
        "files": len(files),
        "bytes": sum(item.stat().st_size for item in files),
        "extensions": dict(extensions.most_common()),
        "license_files": license_files,
        **CATALOG.get(name, {"license": "unknown", "use": [], "validation_status": "unclassified"}),
    }
    if name == "ppt-master":
        examples = path / "examples"
        result["complete_example_directories"] = len([p for p in examples.iterdir() if p.is_dir()]) if examples.exists() else 0
    if name == "presenton":
        templates = path / "templates"
        result["theme_directories"] = len([p for p in templates.iterdir() if p.is_dir()]) if templates.exists() else 0
    if name == "iconoir":
        icons = path / "icons"
        result["svg_icons"] = len(list(icons.rglob("*.svg"))) if icons.exists() else 0
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("library_root")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    root = Path(args.library_root).resolve()
    groups = [scan_group(path, path.name) for path in sorted(root.iterdir()) if path.is_dir()]
    index = {
        "index_type": "pdu-reference-library-quality-index",
        # The index is written into the library root. Keep this relative so a
        # copied folder or ZIP never points back to the generating machine.
        "root": ".",
        "policy": {
            "default_validation_status": "public-reference",
            "production_validated_rule": "Requires an internal approval record with project scope and reuse permission.",
            "load_rule": "Search the index, inspect two or three candidates, then open only selected preview/spec/source files.",
        },
        "groups": groups,
        "totals": {"files": sum(g["files"] for g in groups), "bytes": sum(g["bytes"] for g in groups)},
    }
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(index["totals"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
