#!/usr/bin/env python3
"""Inspect PPTX OOXML and report objective editable-object categories."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def natural_slide_key(name: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", name)
    return int(match.group(1)) if match else 10**9


def slide_size(zf: zipfile.ZipFile) -> tuple[int, int]:
    root = ET.fromstring(zf.read("ppt/presentation.xml"))
    node = root.find("p:sldSz", NS)
    if node is None:
        return 12192000, 6858000
    return int(node.get("cx", "12192000")), int(node.get("cy", "6858000"))


def bounds(node: ET.Element) -> tuple[int, int, int, int] | None:
    off = node.find(".//a:xfrm/a:off", NS)
    ext = node.find(".//a:xfrm/a:ext", NS)
    if off is None or ext is None:
        return None
    return int(off.get("x", "0")), int(off.get("y", "0")), int(ext.get("cx", "0")), int(ext.get("cy", "0"))


def inspect(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        width, height = slide_size(zf)
        slide_names = sorted(
            (name for name in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
            key=natural_slide_key,
        )
        slides = []
        for number, name in enumerate(slide_names, start=1):
            root = ET.fromstring(zf.read(name))
            text_shapes = 0
            non_text_shapes = 0
            for shape in root.findall(".//p:sp", NS):
                texts = [node.text or "" for node in shape.findall(".//a:t", NS)]
                if any(text.strip() for text in texts):
                    text_shapes += 1
                else:
                    non_text_shapes += 1
            connectors = len(root.findall(".//p:cxnSp", NS))
            groups = len(root.findall(".//p:grpSp", NS))
            tables = len(root.findall(".//a:tbl", NS))
            charts = len(root.findall(".//a:graphicData", NS)) - tables
            pictures = root.findall(".//p:pic", NS)
            full_slide = 0
            independent = 0
            for picture in pictures:
                box = bounds(picture)
                if box and box[2] * box[3] >= width * height * 0.90:
                    full_slide += 1
                else:
                    independent += 1
            notes = []
            non_editable = []
            if full_slide:
                non_editable.append(f"{full_slide} full-slide raster region(s)")
            if independent:
                notes.append("Independent images remain movable but their pixels are not internally editable.")
            slides.append({
                "slide": number,
                "native_text": text_shapes,
                "native_shapes": non_text_shapes + connectors + groups,
                "charts_tables": max(charts, 0) + tables,
                "independent_images": independent,
                "flat_regions": full_slide,
                "non_editable_content": non_editable,
                "notes": notes,
                "detail": {"connectors": connectors, "groups": groups, "charts": max(charts, 0), "tables": tables},
            })
    return {"report_type": "editability-report", "source_pptx": str(path), "slides": slides}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    source = Path(args.pptx).resolve()
    output = Path(args.out).resolve()
    report = inspect(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
