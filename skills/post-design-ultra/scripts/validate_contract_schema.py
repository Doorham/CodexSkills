#!/usr/bin/env python3
"""Validate PDU contracts against their Draft 2020-12 JSON Schemas.

This release/CI validator requires the optional ``jsonschema`` package.
The standard-library validator remains available as validate_contract.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


SCHEMA_FILES = {
    "design-contract": "design-contract.schema.json",
    "deck-contract": "deck-contract.schema.json",
    "slide-contracts": "slide-contract.schema.json",
    "asset-plan": "asset-plan.schema.json",
    "editability-report": "editability-report.schema.json",
    "presentation-qa-report": "presentation-qa-report.schema.json",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+")
    parser.add_argument(
        "--schema-directory",
        default=str(Path(__file__).resolve().parent.parent / "schemas"),
    )
    args = parser.parse_args()
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print(
            json.dumps(
                {
                    "validator": "pdu-contract-jsonschema",
                    "status": "UNAVAILABLE",
                    "error": "Install the optional jsonschema package to run full Draft 2020-12 validation.",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2

    schema_directory = Path(args.schema_directory).resolve()
    reports = []
    failures = 0
    for raw in args.paths:
        path = Path(raw).resolve()
        errors: list[str] = []
        try:
            document = load_json(path)
            if not isinstance(document, dict):
                errors.append("document root must be an object")
            else:
                kind = document.get("contract_type") or document.get("report_type")
                schema_name = SCHEMA_FILES.get(kind)
                if not schema_name:
                    errors.append(f"unsupported contract_type: {kind!r}")
                else:
                    schema = load_json(schema_directory / schema_name)
                    validator = Draft202012Validator(schema)
                    for error in sorted(validator.iter_errors(document), key=lambda item: list(item.absolute_path)):
                        location = "/".join(str(part) for part in error.absolute_path) or "<root>"
                        errors.append(f"{location}: {error.message}")
        except Exception as exc:
            errors.append(f"cannot validate JSON: {exc}")
        failures += bool(errors)
        reports.append({"path": str(path), "status": "FAIL" if errors else "PASS", "errors": errors})
    print(json.dumps({"validator": "pdu-contract-jsonschema", "reports": reports}, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
