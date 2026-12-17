#!/usr/bin/env python3
"""Create a QA contact sheet from rendered pages."""

from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def key(path: Path):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", path.name)]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_dir")
    parser.add_argument("output")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--thumb-width", type=int, default=480)
    args = parser.parse_args()
    source = Path(args.input_dir).resolve()
    images = sorted([p for p in source.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}], key=key)
    if not images:
        raise SystemExit("No rendered images found")
    columns = max(1, args.columns)
    rows = math.ceil(len(images) / columns)
    label_h = 28
    gap = 18
    thumbs = []
    max_h = 0
    for path in images:
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            height = round(image.height * args.thumb_width / image.width)
            thumb = image.resize((args.thumb_width, height), Image.Resampling.LANCZOS)
            thumbs.append((path.name, thumb))
            max_h = max(max_h, height)
    canvas = Image.new("RGB", (columns * args.thumb_width + (columns + 1) * gap, rows * (max_h + label_h) + (rows + 1) * gap), "#ECEFF3")
    draw = ImageDraw.Draw(canvas)
    for index, (name, thumb) in enumerate(thumbs):
        row, col = divmod(index, columns)
        x = gap + col * (args.thumb_width + gap)
        y = gap + row * (max_h + label_h + gap)
        canvas.paste(thumb, (x, y))
        draw.text((x, y + max_h + 6), name, fill="#111827")
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
