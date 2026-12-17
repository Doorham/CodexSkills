"""Local launcher and dependency probe; never installs or downloads packages."""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import platform
import runpy
import struct
import sys
import sysconfig


def emit(value: dict) -> None:
    print(json.dumps(value, ensure_ascii=False, allow_nan=False))


def add_site(path: str | None) -> None:
    if path:
        resolved = Path(path).resolve(strict=True)
        if not resolved.is_dir():
            raise ValueError("Configured package target is not a directory.")
        sys.path.insert(0, str(resolved))


def probe(site_target: str | None) -> int:
    result = {
        "python_ok": False,
        "pillow_ok": False,
        "executable": str(Path(sys.executable).resolve()),
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "bits": struct.calcsize("P") * 8,
        "machine": platform.machine(),
        "abi": "cp%d%d" % sys.version_info[:2],
        "site_target": site_target,
        "error": None,
    }
    try:
        if not (
            sys.platform == "win32"
            and sys.implementation.name == "cpython"
            and (3, 10) <= sys.version_info[:2] <= (3, 14)
            and result["bits"] == 64
            and platform.machine().upper() in {"AMD64", "X86_64"}
            and not sysconfig.get_config_var("Py_GIL_DISABLED")
            and not sysconfig.get_config_var("Py_DEBUG")
        ):
            raise RuntimeError("Requires standard-ABI CPython 3.10-3.14 for Windows x64.")
        result["python_ok"] = True
        add_site(site_target)
        from PIL import Image, ImageDraw, ImageFont, _imaging, _imagingft

        picture = Image.new("RGB", (32, 24), (40, 100, 180))
        for codec in ("PNG", "JPEG"):
            memory = io.BytesIO()
            picture.save(memory, format=codec)
            memory.seek(0)
            with Image.open(memory) as decoded:
                decoded.load()
                if decoded.size != (32, 24) or decoded.mode != "RGB":
                    raise RuntimeError("Pillow %s roundtrip failed." % codec)
                decoded.resize((16, 12), Image.Resampling.LANCZOS)
        fonts = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Fonts"
        font_path = next((fonts / name for name in ("msyh.ttc", "arial.ttf", "segoeui.ttf") if (fonts / name).is_file()), None)
        if font_path is None:
            raise RuntimeError("No supported Windows TrueType font is available for the probe.")
        font = ImageFont.truetype(str(font_path), size=12)
        ImageDraw.Draw(picture).text((0, 0), "00:01.25", font=font, fill="white")
        result["pillow_ok"] = True
        result["pillow_version"] = Image.__version__
        result["pillow_path"] = str(Path(Image.__file__).resolve())
    except Exception as exc:
        result["error"] = "%s: %s" % (type(exc).__name__, exc)
    emit(result)
    return 0 if result["python_ok"] and result["pillow_ok"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Video Review local runtime bootstrap")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--site-target")
    parser.add_argument("--config", type=Path)
    args, remaining = parser.parse_known_args()
    if args.probe:
        return probe(args.site_target)
    if not args.config:
        raise ValueError("Missing runtime configuration; the installing conversation should run the distribution install.ps1.")
    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    if config.get("schema_version") != 1:
        raise ValueError("Unsupported runtime configuration; the conversation should rerun the distribution install.ps1.")
    add_site(config.get("site_packages"))
    # Audio settings are only read by the explicitly requested audio branch.
    # A visual-only call remains usable even if optional audio assets are absent.
    if config.get("audio_config"):
        os.environ["VIDEO_REVIEW_AUDIO_CONFIG"] = config["audio_config"]
    for key, variable in (("ffmpeg", "VIDEO_REVIEW_FFMPEG"), ("ffprobe", "VIDEO_REVIEW_FFPROBE")):
        value = config.get(key)
        if not value or not Path(value).is_file():
            raise FileNotFoundError("Configured %s is unavailable; the conversation should rerun the distribution install.ps1." % key)
        os.environ[variable] = value
    if remaining[:1] == ["--"]:
        remaining = remaining[1:]
    core = Path(__file__).with_name("review_video.py")
    # Resolve sibling modules without changing the embedded runtime's _pth.
    sys.path.insert(0, str(core.resolve().parent))
    sys.argv = [str(core), *remaining]
    runpy.run_path(str(core), run_name="__main__")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
        raise SystemExit(main())
    except Exception as exc:
        emit({"version": 2, "error": str(exc), "warnings": []})
        raise SystemExit(1)
