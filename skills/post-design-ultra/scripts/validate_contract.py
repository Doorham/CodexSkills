#!/usr/bin/env python3
"""Validate PDU contract invariants with the Python standard library only."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REQUIRED: dict[str, tuple[str, ...]] = {
    "design-contract": (
        "id", "audience", "desired_action", "locked_information",
        "information_hierarchy", "density_limits", "visual_regions",
        "assets", "style_constraints", "outputs", "qa",
    ),
    "deck-contract": (
        "id", "design_contract_id", "audience", "desired_action",
        "delivery_context", "chapters", "target_slide_count",
        "density_limits", "rendering_axis", "delivery_chain",
        "editability_expectation", "outputs", "qa",
    ),
    "slide-contracts": ("deck_contract_id", "slides"),
    "asset-plan": ("deck_contract_id", "assets"),
    "editability-report": ("source_pptx", "slides"),
    "presentation-qa-report": (
        "artifact", "route", "checks", "failures", "fallbacks", "verdict",
    ),
}

SLIDE_REQUIRED = (
    "slide", "reader_question", "page_job", "key_message",
    "locked_information", "content_blocks", "visual_regions", "asset_ids",
    "density_limit", "route", "editability_priority", "validation",
)

STATUS_VALUES = {"supplied", "verified", "unknown", "conflict"}
ASSET_SOURCE_VALUES = {"supplied", "verified", "local-approved", "generated", "public-reference", "unknown"}
ASSET_ROUTE_VALUES = {
    "native-shape", "native-chart", "native-table", "independent-image",
    "generated-image", "html-svg", "flat-region",
}
QA_STATUS_VALUES = {"pass", "fail", "skipped", "not-applicable"}
QA_ROUTE_VALUES = {"powerpoint-native", "html-canvas", "image-first-dual", "reconstruction", "image-only"}
MANDATORY_PRESENTATION_CHECKS = {
    "mechanical-overflow-preflight", "full-size-every-page", "contact-sheet",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def document_type(data: dict[str, Any]) -> Any:
    return data.get("contract_type") or data.get("report_type")


def missing_keys(obj: dict[str, Any], keys: tuple[str, ...]) -> list[str]:
    return [key for key in keys if key not in obj]


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def require_string(obj: dict[str, Any], key: str, errors: list[str], context: str) -> None:
    if not nonempty_string(obj.get(key)):
        errors.append(f"{context}.{key} must be a non-empty string")


def require_string_list(
    obj: dict[str, Any], key: str, errors: list[str], context: str, *, min_items: int = 0,
) -> list[str] | None:
    value = obj.get(key)
    if not isinstance(value, list):
        errors.append(f"{context}.{key} must be a list")
        return None
    if len(value) < min_items:
        errors.append(f"{context}.{key} must contain at least {min_items} item(s)")
    for index, item in enumerate(value):
        if not nonempty_string(item):
            errors.append(f"{context}.{key}[{index}] must be a non-empty string")
    return value


def require_audience(data: dict[str, Any], errors: list[str], context: str) -> None:
    audience = data.get("audience")
    if not isinstance(audience, dict):
        errors.append(f"{context}.audience must be an object")
        return
    require_string(audience, "primary", errors, f"{context}.audience")
    require_string(audience, "viewing_context", errors, f"{context}.audience")


def require_qa_buckets(data: dict[str, Any], key: str, errors: list[str], context: str) -> None:
    qa = data.get(key)
    if not isinstance(qa, dict):
        errors.append(f"{context}.{key} must be an object with mechanical/factual/visual lists")
        return
    require_string_list(qa, "mechanical", errors, f"{context}.{key}", min_items=1)
    require_string_list(qa, "factual", errors, f"{context}.{key}")
    require_string_list(qa, "visual", errors, f"{context}.{key}", min_items=1)


def require_output_list(data: dict[str, Any], errors: list[str], context: str, *, require_role: bool) -> None:
    outputs = data.get("outputs")
    if not isinstance(outputs, list) or not outputs:
        errors.append(f"{context}.outputs must be a non-empty list")
        return
    for index, output in enumerate(outputs):
        item_context = f"{context}.outputs[{index}]"
        if not isinstance(output, dict):
            errors.append(f"{item_context} must be an object")
            continue
        require_string(output, "format", errors, item_context)
        require_string(output, "path", errors, item_context)
        if require_role:
            require_string(output, "role", errors, item_context)
        if "editable" in output and not isinstance(output["editable"], bool):
            errors.append(f"{item_context}.editable must be boolean")


def validate_design(data: dict[str, Any], errors: list[str]) -> None:
    context = "design-contract"
    require_string(data, "id", errors, context)
    require_audience(data, errors, context)
    require_string(data, "desired_action", errors, context)

    locked = data.get("locked_information")
    if not isinstance(locked, list) or not locked:
        errors.append(f"{context}.locked_information must be a non-empty list")
    else:
        for index, item in enumerate(locked):
            item_context = f"{context}.locked_information[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{item_context} must be an object")
                continue
            require_string(item, "value", errors, item_context)
            if item.get("status") not in STATUS_VALUES:
                errors.append(f"{item_context}.status is invalid")

    hierarchy = data.get("information_hierarchy")
    levels: list[int] = []
    if not isinstance(hierarchy, list) or not hierarchy:
        errors.append(f"{context}.information_hierarchy must be a non-empty list")
    else:
        for index, item in enumerate(hierarchy):
            item_context = f"{context}.information_hierarchy[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{item_context} must be an object")
                continue
            level = item.get("level")
            if not isinstance(level, int) or isinstance(level, bool) or level < 1:
                errors.append(f"{item_context}.level must be a positive integer")
            else:
                levels.append(level)
            require_string(item, "content_role", errors, item_context)
        if len(levels) != len(set(levels)):
            errors.append(f"{context}.information_hierarchy levels must be unique")

    density = data.get("density_limits")
    if not isinstance(density, dict):
        errors.append(f"{context}.density_limits must be an object")
    else:
        primary_count = density.get("primary_message_count")
        word_budget = density.get("body_word_budget")
        if not isinstance(primary_count, int) or isinstance(primary_count, bool) or primary_count < 1:
            errors.append(f"{context}.density_limits.primary_message_count must be a positive integer")
        if not isinstance(word_budget, int) or isinstance(word_budget, bool) or word_budget < 0:
            errors.append(f"{context}.density_limits.body_word_budget must be a non-negative integer")

    regions = data.get("visual_regions")
    if not isinstance(regions, list) or not regions:
        errors.append(f"{context}.visual_regions must be a non-empty list")
    else:
        for index, region in enumerate(regions):
            item_context = f"{context}.visual_regions[{index}]"
            if not isinstance(region, dict):
                errors.append(f"{item_context} must be an object")
                continue
            require_string(region, "name", errors, item_context)
            require_string(region, "purpose", errors, item_context)

    assets = data.get("assets")
    if not isinstance(assets, list):
        errors.append(f"{context}.assets must be a list")
    else:
        for index, asset in enumerate(assets):
            item_context = f"{context}.assets[{index}]"
            if not isinstance(asset, dict):
                errors.append(f"{item_context} must be an object")
                continue
            require_string(asset, "id", errors, item_context)
            require_string(asset, "purpose", errors, item_context)
            if asset.get("source_status") not in ASSET_SOURCE_VALUES:
                errors.append(f"{item_context}.source_status is invalid")

    style = data.get("style_constraints")
    if not isinstance(style, dict):
        errors.append(f"{context}.style_constraints must be an object")
    else:
        require_string_list(style, "typography", errors, f"{context}.style_constraints", min_items=1)
        require_string_list(style, "color_roles", errors, f"{context}.style_constraints", min_items=1)
        require_string_list(style, "prohibited", errors, f"{context}.style_constraints")

    require_output_list(data, errors, context, require_role=False)
    require_qa_buckets(data, "qa", errors, context)


def validate_deck(data: dict[str, Any], errors: list[str]) -> None:
    context = "deck-contract"
    require_string(data, "id", errors, context)
    require_string(data, "design_contract_id", errors, context)
    require_audience(data, errors, context)
    require_string(data, "desired_action", errors, context)
    require_string(data, "delivery_context", errors, context)
    require_string(data, "editability_expectation", errors, context)

    count = data.get("target_slide_count")
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        errors.append(f"{context}.target_slide_count must be a positive integer")

    chapters = data.get("chapters")
    chapter_slides: list[int] = []
    if not isinstance(chapters, list) or not chapters:
        errors.append(f"{context}.chapters must be a non-empty list")
    else:
        for index, chapter in enumerate(chapters):
            item_context = f"{context}.chapters[{index}]"
            if not isinstance(chapter, dict):
                errors.append(f"{item_context} must be an object")
                continue
            require_string(chapter, "id", errors, item_context)
            require_string(chapter, "title", errors, item_context)
            slides = chapter.get("slides")
            if not isinstance(slides, list) or not slides:
                errors.append(f"{item_context}.slides must be a non-empty list")
                continue
            for slide in slides:
                if not isinstance(slide, int) or isinstance(slide, bool) or slide < 1:
                    errors.append(f"{item_context}.slides must contain positive integers")
                else:
                    chapter_slides.append(slide)
        if len(chapter_slides) != len(set(chapter_slides)):
            errors.append(f"{context}.chapters cannot assign a slide more than once")
        if isinstance(count, int) and not isinstance(count, bool) and count > 0:
            expected = list(range(1, count + 1))
            if sorted(chapter_slides) != expected:
                errors.append(f"{context}.chapters must cover slides 1..{count} exactly; found {sorted(chapter_slides)}")

    density = data.get("density_limits")
    if not isinstance(density, dict) or not density:
        errors.append(f"{context}.density_limits must be a non-empty object")
    if data.get("rendering_axis") not in {"powerpoint-native", "html-canvas"}:
        errors.append(f"{context}.rendering_axis must be powerpoint-native or html-canvas")
    if data.get("delivery_chain") not in {"direct-native", "image-first-dual", "image-only", "audit-only"}:
        errors.append(f"{context}.delivery_chain is invalid")
    require_output_list(data, errors, context, require_role=True)
    require_qa_buckets(data, "qa", errors, context)


def validate_slides(data: dict[str, Any], errors: list[str]) -> None:
    context = "slide-contracts"
    require_string(data, "deck_contract_id", errors, context)
    slides = data.get("slides")
    if not isinstance(slides, list) or not slides:
        errors.append(f"{context}.slides must be a non-empty list")
        return
    numbers: list[int] = []
    for index, slide in enumerate(slides):
        item_context = f"{context}.slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{item_context} must be an object")
            continue
        for key in missing_keys(slide, SLIDE_REQUIRED):
            errors.append(f"{item_context} missing required field: {key}")
        number = slide.get("slide")
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            errors.append(f"{item_context}.slide must be a positive integer")
        else:
            numbers.append(number)
        for key in ("reader_question", "page_job", "key_message", "density_limit", "route", "editability_priority"):
            require_string(slide, key, errors, item_context)
        require_string_list(slide, "locked_information", errors, item_context)
        require_string_list(slide, "content_blocks", errors, item_context, min_items=1)
        require_string_list(slide, "asset_ids", errors, item_context)
        regions = slide.get("visual_regions")
        if not isinstance(regions, list) or not regions:
            errors.append(f"{item_context}.visual_regions must be a non-empty list")
        else:
            for region_index, region in enumerate(regions):
                region_context = f"{item_context}.visual_regions[{region_index}]"
                if not isinstance(region, dict):
                    errors.append(f"{region_context} must be an object")
                    continue
                require_string(region, "name", errors, region_context)
                require_string(region, "purpose", errors, region_context)
        require_qa_buckets(slide, "validation", errors, item_context)
    if numbers != list(range(1, len(slides) + 1)):
        errors.append(f"{context}.slide numbers must be contiguous from 1; found {numbers}")


def validate_asset_plan(data: dict[str, Any], errors: list[str]) -> None:
    context = "asset-plan"
    require_string(data, "deck_contract_id", errors, context)
    assets = data.get("assets")
    if not isinstance(assets, list):
        errors.append(f"{context}.assets must be a list")
        return
    for index, asset in enumerate(assets):
        item_context = f"{context}.assets[{index}]"
        if not isinstance(asset, dict):
            errors.append(f"{item_context} must be an object")
            continue
        for key in ("id", "purpose", "rights_status"):
            require_string(asset, key, errors, item_context)
        targets = asset.get("target_slides")
        if not isinstance(targets, list) or not targets:
            errors.append(f"{item_context}.target_slides must be a non-empty list")
        elif any(not isinstance(value, int) or isinstance(value, bool) or value < 1 for value in targets):
            errors.append(f"{item_context}.target_slides must contain positive integers")
        elif len(targets) != len(set(targets)):
            errors.append(f"{item_context}.target_slides must be unique")
        if asset.get("source_status") not in ASSET_SOURCE_VALUES:
            errors.append(f"{item_context}.source_status is invalid")
        if asset.get("route") not in ASSET_ROUTE_VALUES:
            errors.append(f"{item_context}.route is invalid")
        require_string_list(asset, "qa", errors, item_context, min_items=1)


def validate_editability(data: dict[str, Any], errors: list[str]) -> None:
    context = "editability-report"
    require_string(data, "source_pptx", errors, context)
    slides = data.get("slides")
    if not isinstance(slides, list) or not slides:
        errors.append(f"{context}.slides must be a non-empty list")
        return
    numbers: list[int] = []
    count_fields = ("native_text", "native_shapes", "charts_tables", "independent_images", "flat_regions")
    for index, slide in enumerate(slides):
        item_context = f"{context}.slides[{index}]"
        if not isinstance(slide, dict):
            errors.append(f"{item_context} must be an object")
            continue
        number = slide.get("slide")
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            errors.append(f"{item_context}.slide must be a positive integer")
        else:
            numbers.append(number)
        for key in count_fields:
            value = slide.get(key)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                errors.append(f"{item_context}.{key} must be a non-negative integer")
        require_string_list(slide, "non_editable_content", errors, item_context)
        if "notes" in slide:
            require_string_list(slide, "notes", errors, item_context)
    if numbers != list(range(1, len(slides) + 1)):
        errors.append(f"{context}.slide numbers must be contiguous from 1; found {numbers}")


def validate_presentation_qa(data: dict[str, Any], errors: list[str]) -> None:
    context = "presentation-qa-report"
    require_string(data, "artifact", errors, context)
    if data.get("route") not in QA_ROUTE_VALUES:
        errors.append(f"{context}.route is invalid")
    checks = data.get("checks")
    by_name: dict[str, dict[str, Any]] = {}
    if not isinstance(checks, list) or not checks:
        errors.append(f"{context}.checks must be a non-empty list")
    else:
        for index, check in enumerate(checks):
            item_context = f"{context}.checks[{index}]"
            if not isinstance(check, dict):
                errors.append(f"{item_context} must be an object")
                continue
            require_string(check, "name", errors, item_context)
            require_string(check, "method", errors, item_context)
            require_string_list(check, "evidence", errors, item_context, min_items=1)
            if check.get("status") not in QA_STATUS_VALUES:
                errors.append(f"{item_context}.status is invalid")
            name = check.get("name")
            if nonempty_string(name):
                if name in by_name:
                    errors.append(f"{context}.checks names must be unique: {name}")
                by_name[name] = check
    failures = require_string_list(data, "failures", errors, context)
    fallbacks = require_string_list(data, "fallbacks", errors, context)
    verdict = data.get("verdict")
    if verdict not in {"pass", "conditional-pass", "fail"}:
        errors.append(f"{context}.verdict is invalid")
    failed_checks = [check for check in by_name.values() if check.get("status") == "fail"]
    skipped_checks = [check for check in by_name.values() if check.get("status") == "skipped"]
    if failed_checks and verdict != "fail":
        errors.append(f"{context}.verdict must be fail when any check failed")
    if failures and verdict == "pass":
        errors.append(f"{context}.verdict cannot be pass when failures are recorded")
    if failed_checks and isinstance(failures, list) and not failures:
        errors.append(f"{context}.failures must describe failed checks")
    if skipped_checks and isinstance(fallbacks, list) and not fallbacks:
        errors.append(f"{context}.fallbacks must explain skipped checks")
    if verdict in {"pass", "conditional-pass"}:
        for name in sorted(MANDATORY_PRESENTATION_CHECKS):
            check = by_name.get(name)
            if not check:
                errors.append(f"{context} missing mandatory check: {name}")
            elif check.get("status") != "pass":
                errors.append(f"{context} mandatory check must pass: {name}")


VALIDATORS = {
    "design-contract": validate_design,
    "deck-contract": validate_deck,
    "slide-contracts": validate_slides,
    "asset-plan": validate_asset_plan,
    "editability-report": validate_editability,
    "presentation-qa-report": validate_presentation_qa,
}


def validate_data(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["document root must be an object"]
    kind = document_type(data)
    if kind not in REQUIRED:
        return [f"unsupported contract_type: {kind!r}"]
    errors = [f"missing required field: {key}" for key in missing_keys(data, REQUIRED[kind])]
    VALIDATORS[kind](data, errors)
    return errors


def add_bundle_errors(documents: list[dict[str, Any]], errors_by_index: list[list[str]]) -> None:
    decks = {
        document.get("id"): document
        for document in documents
        if isinstance(document, dict) and document_type(document) == "deck-contract" and nonempty_string(document.get("id"))
    }
    for index, document in enumerate(documents):
        if not isinstance(document, dict):
            continue
        kind = document_type(document)
        if kind not in {"slide-contracts", "asset-plan"}:
            continue
        deck_id = document.get("deck_contract_id")
        deck = decks.get(deck_id)
        if not deck:
            continue
        target_count = deck.get("target_slide_count")
        if kind == "slide-contracts" and isinstance(document.get("slides"), list) and isinstance(target_count, int):
            if len(document["slides"]) != target_count:
                errors_by_index[index].append(
                    f"bundle slide count must match deck target_slide_count {target_count}; found {len(document['slides'])}"
                )
        if kind == "asset-plan" and isinstance(document.get("assets"), list) and isinstance(target_count, int):
            for asset_index, asset in enumerate(document["assets"]):
                if not isinstance(asset, dict) or not isinstance(asset.get("target_slides"), list):
                    continue
                outside = [value for value in asset["target_slides"] if isinstance(value, int) and value > target_count]
                if outside:
                    errors_by_index[index].append(
                        f"assets[{asset_index}].target_slides exceed deck page count {target_count}: {outside}"
                    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    paths = [Path(raw).resolve() for raw in args.paths]
    documents: list[Any] = []
    errors_by_index: list[list[str]] = []
    for path in paths:
        try:
            document = load_json(path)
            documents.append(document)
            errors_by_index.append(validate_data(document))
        except Exception as exc:
            documents.append({})
            errors_by_index.append([f"cannot parse JSON: {exc}"])
    add_bundle_errors(documents, errors_by_index)
    reports = [
        {"path": str(path), "status": "FAIL" if errors else "PASS", "errors": errors}
        for path, errors in zip(paths, errors_by_index)
    ]
    print(json.dumps({"validator": "pdu-contract-stdlib", "reports": reports}, ensure_ascii=False, indent=2))
    return 1 if any(errors_by_index) else 0


if __name__ == "__main__":
    raise SystemExit(main())
