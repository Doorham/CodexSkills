#!/usr/bin/env python3
"""Fast, read-only extraction and diffing for Premiere Pro .prproj files."""

from __future__ import annotations

import argparse
import base64
import gzip
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

TICKS_PER_SECOND = 254_016_000_000
MAIN_FRAME_RE = re.compile(r"^MainFrame\s*\(\s*(\d+)\s*\)(?:\.png)?$", re.IGNORECASE)
EXTRA_FRAME_RE = re.compile(r"^ExtraFrame\s*\(\s*(\d+)\s*\)(?:\.png)?$", re.IGNORECASE)
PROCESS_STARTED = time.perf_counter()
DEFAULT_TIMEOUT_SECONDS = 17.0


def read_project(path: Path) -> bytes:
    with path.open("rb") as handle:
        magic = handle.read(2)
        handle.seek(0)
        return gzip.GzipFile(fileobj=handle).read() if magic == b"\x1f\x8b" else handle.read()


def pick_sequence(root: ET.Element, requested: str | None, by_id: dict[str, ET.Element], by_uid: dict[str, ET.Element]) -> tuple[ET.Element, bool]:
    sequences = [node for node in root.iter("Sequence") if node.findtext("Name")]
    if not sequences:
        raise RuntimeError("No named Sequence found")
    if requested:
        exact = [node for node in sequences if node.findtext("Name") == requested]
        if len(exact) == 1:
            return exact[0], False
        partial = [node for node in sequences if requested.casefold() in (node.findtext("Name") or "").casefold()]
        if len(partial) == 1:
            return partial[0], False
        names = [node.findtext("Name") for node in sequences]
        raise RuntimeError(f"Sequence selection is ambiguous or missing: {requested!r}; available={names}")

    def duration(node: ET.Element) -> int:
        second = node.find("./TrackGroups/TrackGroup[@Index='0']/Second")
        if second is None or second.get("ObjectRef") not in by_id:
            return 0
        group = by_id[second.get("ObjectRef")]
        maximum = 0
        for track_ref in group.findall("./TrackGroup/Tracks/Track"):
            track = by_uid.get(track_ref.get("ObjectURef"))
            if track is None:
                continue
            for item_ref in track.findall(".//ClipItems/TrackItems/TrackItem"):
                item = by_id.get(item_ref.get("ObjectRef"))
                if item is not None:
                    maximum = max(maximum, int(item.findtext(".//End") or 0))
        return maximum

    return max(sequences, key=duration), True


def resolve_asset(item: ET.Element, by_id: dict[str, ET.Element], by_uid: dict[str, ET.Element]) -> tuple[str, str]:
    subclip_ref = item.find(".//SubClip")
    if subclip_ref is None:
        return "", ""
    subclip = by_id.get(subclip_ref.get("ObjectRef"))
    if subclip is None:
        return "", ""
    name = subclip.findtext("Name") or ""
    clip_ref = subclip.find("Clip")
    clip = by_id.get(clip_ref.get("ObjectRef")) if clip_ref is not None else None
    source_ref = clip.find(".//Source") if clip is not None else None
    source = by_id.get(source_ref.get("ObjectRef")) if source_ref is not None else None
    media_ref = source.find(".//Media") if source is not None else None
    media = by_uid.get(media_ref.get("ObjectURef")) if media_ref is not None else None
    path = media.findtext("ActualMediaFilePath") if media is not None else ""
    return name, path or ""


PLAUSIBLE_CAPTION = re.compile(r"^[ -~一-鿿　-〿＀-￯…—‘’“”]+$")


def decode_formatted_text(b64: str) -> str:
    """Decode a caption FormattedTextData blob (base64; length-prefixed UTF-8 payload)."""
    try:
        blob = base64.b64decode(b64)
    except Exception:
        return ""
    candidates: list[str] = []
    for i in range(len(blob) - 4):
        size = int.from_bytes(blob[i : i + 4], "little")
        if not 0 < size <= len(blob) - i - 4:
            continue
        try:
            text = blob[i + 4 : i + 4 + size].decode("utf-8")
        except UnicodeDecodeError:
            continue
        if text and PLAUSIBLE_CAPTION.match(text):
            candidates.append(text)
    cjk = [text for text in candidates if re.search(r"[一-鿿]", text)]
    chosen = cjk if cjk else candidates[-1:]
    return " ".join(dict.fromkeys(chosen))


def formatted_text_payloads(root: ET.Element) -> dict[str, str]:
    """Index shared caption payloads; empty references must not replace data."""
    return {
        node.get("BinaryHash"): (node.text or "").strip()
        for node in root.iter("FormattedTextData")
        if node.get("BinaryHash") and (node.text or "").strip()
    }


def caption_text(
    item: ET.Element,
    by_id: dict[str, ET.Element],
    payloads_by_hash: dict[str, str],
) -> str:
    texts: list[str] = []
    for block_ref in item.findall(".//BlockVector/BlockVectorItem"):
        block = by_id.get(block_ref.get("ObjectRef"))
        if block is None:
            continue
        for ftd in block.iter("FormattedTextData"):
            payload = (ftd.text or "").strip()
            if not payload:
                payload = payloads_by_hash.get(ftd.get("BinaryHash"), "")
            decoded = decode_formatted_text(payload)
            if decoded:
                texts.append(decoded)
    return " | ".join(texts)


def extract(path: Path, sequence_name: str | None, tail_seconds: float) -> dict:
    started = time.perf_counter()
    root = ET.fromstring(read_project(path))
    by_id = {node.get("ObjectID"): node for node in root.iter() if node.get("ObjectID")}
    by_uid = {node.get("ObjectUID"): node for node in root.iter() if node.get("ObjectUID")}
    payloads_by_hash = formatted_text_payloads(root)
    sequence, assumed = pick_sequence(root, sequence_name, by_id, by_uid)
    second = sequence.find("./TrackGroups/TrackGroup[@Index='0']/Second")
    if second is None:
        raise RuntimeError("Selected sequence has no video TrackGroup")
    group = by_id[second.get("ObjectRef")]
    all_items: list[dict] = []

    for track_ref in group.findall("./TrackGroup/Tracks/Track"):
        track_index = int(track_ref.get("Index"))
        track = by_uid.get(track_ref.get("ObjectURef"))
        if track is None:
            continue
        for item_ref in track.findall(".//ClipItems/TrackItems/TrackItem"):
            item = by_id.get(item_ref.get("ObjectRef"))
            if item is None:
                continue
            start = int(item.findtext(".//Start") or 0) / TICKS_PER_SECOND
            end = int(item.findtext(".//End") or 0) / TICKS_PER_SECOND
            texts: list[str] = []
            components_ref = item.find(".//Components")
            if components_ref is not None:
                chain = by_id.get(components_ref.get("ObjectRef"))
                if chain is not None:
                    for component_ref in chain.findall(".//Components/Component"):
                        component = by_id.get(component_ref.get("ObjectRef"))
                        value = component.findtext(".//InstanceName") if component is not None else None
                        if value:
                            texts.append(value)
            asset_name, asset_path = resolve_asset(item, by_id, by_uid)
            all_items.append(
                {
                    "track": track_index,
                    "start": round(start, 3),
                    "end": round(end, 3),
                    "text": " | ".join(texts),
                    "asset_name": asset_name,
                    "asset_path": asset_path,
                }
            )

    caption_items: list[dict] = []
    for group_ref in sequence.findall("./TrackGroups/TrackGroup"):
        if group_ref.get("Index") == "0":
            continue
        group_second = group_ref.find("Second")
        if group_second is None:
            continue
        caption_group = by_id.get(group_second.get("ObjectRef"))
        if caption_group is None:
            continue
        for track_ref in caption_group.findall("./TrackGroup/Tracks/Track"):
            caption_track_index = int(track_ref.get("Index"))
            track = by_uid.get(track_ref.get("ObjectURef"))
            if track is None:
                continue
            for item_ref in track.findall(".//TrackItems/TrackItem"):
                item = by_id.get(item_ref.get("ObjectRef"))
                if item is None or "Caption" not in item.tag:
                    continue
                start = int(item.findtext(".//Start") or 0) / TICKS_PER_SECOND
                end = int(item.findtext(".//End") or 0) / TICKS_PER_SECOND
                asset_name, asset_path = resolve_asset(item, by_id, by_uid)
                caption_items.append(
                    {
                        "track": caption_track_index,
                        "start": round(start, 3),
                        "end": round(end, 3),
                        "text": caption_text(item, by_id, payloads_by_hash),
                        "asset_name": asset_name,
                        "asset_path": asset_path,
                        "kind": "caption",
                    }
                )

    duration = max((entry["end"] for entry in all_items), default=0)
    text_items = [entry for entry in all_items if entry["text"]]
    cards = [
        entry
        for entry in all_items
        if re.search(r"(?:MainFrame|ExtraFrame)", entry["asset_name"], re.IGNORECASE)
    ]
    tail_start = max(0, duration - tail_seconds)
    stat = path.stat()
    return {
        "project": str(path.resolve()),
        "modified_utc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
        "size_bytes": stat.st_size,
        "sequence": sequence.findtext("Name"),
        "sequence_was_assumed": assumed,
        "duration_seconds": duration,
        "text_item_count": len(text_items),
        "text_items": text_items,
        "caption_item_count": len(caption_items),
        "caption_items": caption_items,
        "scene_card_assets": cards,
        "tail_items": [
            entry
            for entry in all_items + caption_items
            if entry["end"] > tail_start and (entry["text"] or entry in cards)
        ],
        "extract_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def comparable(entry: dict) -> tuple:
    return tuple(entry.get(key) for key in ("track", "start", "end", "text", "asset_name", "asset_path"))


def frame_number(asset_name: str, pattern: re.Pattern[str]) -> int | None:
    match = pattern.fullmatch(asset_name.strip())
    return int(match.group(1)) if match else None


def overlaps(entry: dict, start: float, end: float) -> bool:
    return float(entry["start"]) < end and float(entry["end"]) > start


def select_scene(result: dict, requested: str) -> None:
    """Restrict a complete sequence parse to one requested shot group or full shot number."""
    target = requested.strip()
    if not target.isdigit():
        raise RuntimeError(f"Scene target must contain digits only: {requested!r}")

    cards = result.get("scene_card_assets", [])
    main_cards = [
        (number, entry)
        for entry in cards
        if (number := frame_number(entry.get("asset_name", ""), MAIN_FRAME_RE)) is not None
    ]
    if not main_cards:
        raise RuntimeError("No MainFrame assets were found in the selected sequence")

    target_number = int(target)
    matching_main = [(number, entry) for number, entry in main_cards if number == target_number]
    selected_main_number: int
    selected_start: float
    selected_end: float
    resolved_numbers: list[str]

    if matching_main:
        selected_main_number = target_number
        selected_start = min(float(entry["start"]) for _, entry in matching_main)
        selected_end = max(float(entry["end"]) for _, entry in matching_main)
        extras = sorted(
            {
                (number, float(entry["start"]))
                for entry in cards
                if overlaps(entry, selected_start, selected_end)
                and (number := frame_number(entry.get("asset_name", ""), EXTRA_FRAME_RE)) is not None
            },
            key=lambda pair: pair[1],
        )
        resolved_numbers = (
            [f"{selected_main_number:02d}{number:02d}" for number, _ in extras]
            if extras
            else [f"{selected_main_number:02d}00"]
        )
    else:
        candidates: list[tuple[int, int, float, float]] = []
        for main_number, main_entry in main_cards:
            main_start = float(main_entry["start"])
            main_end = float(main_entry["end"])
            extras = [
                (number, entry)
                for entry in cards
                if overlaps(entry, main_start, main_end)
                and (number := frame_number(entry.get("asset_name", ""), EXTRA_FRAME_RE)) is not None
            ]
            if extras:
                for extra_number, extra_entry in extras:
                    if f"{main_number:02d}{extra_number:02d}" == target:
                        candidates.append(
                            (main_number, extra_number, float(extra_entry["start"]), float(extra_entry["end"]))
                        )
            elif f"{main_number:02d}00" == target:
                candidates.append((main_number, 0, main_start, main_end))

        unique_candidates = list(dict.fromkeys(candidates))
        if len(unique_candidates) != 1:
            raise RuntimeError(
                f"Scene target is missing or ambiguous: {requested!r}; matches={len(unique_candidates)}"
            )
        selected_main_number, extra_number, selected_start, selected_end = unique_candidates[0]
        resolved_numbers = [f"{selected_main_number:02d}{extra_number:02d}"]

    selected_cards = [entry for entry in cards if overlaps(entry, selected_start, selected_end)]
    selected_text = [
        entry for entry in result.get("text_items", []) if overlaps(entry, selected_start, selected_end)
    ]
    selected_captions = [
        entry for entry in result.get("caption_items", []) if overlaps(entry, selected_start, selected_end)
    ]
    scene_items = sorted(
        selected_text + selected_captions,
        key=lambda entry: (float(entry["start"]), int(entry["track"])),
    )

    result["scene_selection"] = {
        "requested": target,
        "resolved_scene_numbers": resolved_numbers,
        "start": round(selected_start, 3),
        "end": round(selected_end, 3),
        "duration_seconds": round(selected_end - selected_start, 3),
    }
    result["text_items"] = selected_text
    result["text_item_count"] = len(selected_text)
    result["caption_items"] = selected_captions
    result["caption_item_count"] = len(selected_captions)
    result["scene_card_assets"] = selected_cards
    result["scene_items"] = scene_items
    result.pop("tail_items", None)


def add_diff(current: dict, baseline: dict) -> None:
    old_entries = baseline.get("text_items", []) + baseline.get("scene_card_assets", []) + baseline.get("caption_items", [])
    new_entries = current.get("text_items", []) + current.get("scene_card_assets", []) + current.get("caption_items", [])
    old = {comparable(entry): entry for entry in old_entries}
    new = {comparable(entry): entry for entry in new_entries}
    current["diff"] = {
        "duration_change_seconds": round(current["duration_seconds"] - baseline.get("duration_seconds", 0), 3),
        "text_item_count_change": current["text_item_count"] - baseline.get("text_item_count", 0),
        "caption_item_count_change": current.get("caption_item_count", 0) - baseline.get("caption_item_count", 0),
        "added": [new[key] for key in new.keys() - old.keys()],
        "removed": [old[key] for key in old.keys() - new.keys()],
    }


def timeout_seconds(value: str) -> float:
    seconds = float(value)
    if not 0 < seconds <= 20:
        raise argparse.ArgumentTypeError("timeout must be greater than 0 and at most 20 seconds")
    return seconds


def run_guarded(command: list[str], timeout: float) -> int:
    """Kill a blocked reader process and discard incomplete JSON on timeout."""
    try:
        if timeout <= 0:
            raise subprocess.TimeoutExpired(command, timeout)
        completed = subprocess.run(command, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        print(json.dumps({"error": "timeout", "timeout_seconds": round(max(0, timeout), 3),
                          "operation": "project reader terminated; incomplete output discarded"},
                         ensure_ascii=True), file=sys.stderr)
        return 124
    sys.stdout.buffer.write(completed.stdout)
    sys.stderr.buffer.write(completed.stderr)
    return completed.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--sequence")
    parser.add_argument(
        "--scene",
        help="Restrict output to a requested shot group or full shot number, such as 23 or 2301.",
    )
    parser.add_argument("--tail-seconds", type=float, default=45)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--save-baseline", type=Path)
    parser.add_argument(
        "--timeout-seconds", type=timeout_seconds, default=DEFAULT_TIMEOUT_SECONDS,
        help="Reader watchdog budget, at most 20 seconds (default: 17 to reserve reply time).",
    )
    parser.add_argument("--_read-worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument(
        "--ascii-safe",
        action="store_true",
        help="Escape non-ASCII characters in stdout JSON for garbling terminal transports.",
    )
    args = parser.parse_args()

    if not args._read_worker:
        command = [sys.executable, os.path.abspath(__file__), *sys.argv[1:], "--_read-worker"]
        return run_guarded(command, args.timeout_seconds - (time.perf_counter() - PROCESS_STARTED))

    if not args.project.is_file():
        parser.error(f"Exact project path does not exist: {args.project}")
    result = extract(args.project, args.sequence, args.tail_seconds)
    if args.scene:
        select_scene(result, args.scene)
    if args.baseline:
        with args.baseline.open("r", encoding="utf-8") as handle:
            add_diff(result, json.load(handle))
    if args.save_baseline:
        with args.save_baseline.open("w", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
    json.dump(result, sys.stdout, ensure_ascii=args.ascii_safe, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
