# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10"]
# ///
"""Read-only luma summaries for opaque stills. The program writes only stdout."""
import argparse
from pathlib import Path
import json
import sys

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required. Run with uv run --script or use visual review.")


def box(text, width, height):
    parts = [float(v) for v in text.split(",")]
    if len(parts) != 4:
        raise ValueError("box requires left,top,right,bottom")
    x0, y0, x1, y1 = parts
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise ValueError("invalid normalized box " + text)
    rect = tuple(round(x * size) for x, size in zip(parts, (width, height) * 2))
    if rect[2] <= rect[0] or rect[3] <= rect[1]:
        raise ValueError("empty pixel box " + text)
    return rect


def stats(im, rect):
    hist = im.crop(rect).histogram()
    n = sum(hist)
    return dict(box=rect,
                mean=round(sum(i * v for i, v in enumerate(hist)) / n, 1),
                below48_pct=round(100 * sum(hist[:48]) / n, 1),
                at_least192_pct=round(100 * sum(hist[192:]) / n, 1))


def analyze(name, frame, samples):
    with Image.open(name) as src:
        if src.mode not in ("RGB", "RGBA", "L", "P"):
            raise ValueError("use an 8-bit RGB, palette or grayscale still")
        if getattr(src, "is_animated", False):
            raise ValueError("select a single frame first")
        image = ImageOps.exif_transpose(src)
        if image.mode == "RGBA" or "transparency" in image.info:
            if image.convert("RGBA").getchannel("A").getextrema()[0] < 255:
                raise ValueError("transparent pixels need an explicit display background")
        y = image.convert("RGB").convert("L", (0.2126, 0.7152, 0.0722, 0.0))
    regions = {"frame": stats(y, box(frame, *y.size))}
    for spec in samples:
        label, coords = spec.split("=", 1)
        if not label or label in regions:
            raise ValueError("use distinct, non-empty sample names")
        regions[label] = stats(y, box(coords, *y.size))
    return dict(file=Path(name).name, size=y.size, regions=regions)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("images", nargs="+")
    p.add_argument("--frame", default="0,0,1,1", help="normalized active picture rectangle")
    p.add_argument("--sample", action="append", default=[], help="name=left,top,right,bottom")
    opts = p.parse_args()
    failed = False
    for filename in opts.images:
        try:
            print(json.dumps(analyze(filename, opts.frame, opts.sample), ensure_ascii=False))
        except (ValueError, OSError, Image.DecompressionBombError) as exc:
            print(f"{filename}: {exc}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))
