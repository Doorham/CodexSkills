#!/usr/bin/env python3
"""video-review v2 — visual pass.

Usage and behavior are documented in ../references/usage.md.
Sparse sampling uses input-side seek (fast, accurate); scene detection is a
single downscaled pass with a timeout and a uniform fallback.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCHEMA_VERSION = 2
TOOL_REVISION = "2.2.4"
DEFAULT_SAMPLES = 16
MAX_SAMPLES = 64
DEFAULT_WIDTH = 480
HD_WIDTH = 1280
SCENE_TIMEOUT = 180
MIN_GAP = 0.4
ACTIVE_AUDIO = []


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def finite_float(value, label="number") -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid {label}: {value!r}.") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite.")
    return number


def optional_float(value):
    try:
        return finite_float(value)
    except ValueError:
        return None


def run(cmd, *, timeout=None, capture_stdout=True):
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture_stdout else subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
    )


def validate_executable(value: str, program: str, setting: str) -> str:
    """Validate an explicit runtime path; never replace an invalid override."""
    candidate = Path(value)
    if not value or not candidate.is_absolute():
        raise RuntimeError(f"{setting} must be an absolute path to the {program} executable.")
    if not candidate.is_file():
        raise RuntimeError(f"{setting} does not name an existing executable file: {candidate}")
    try:
        checked = run([str(candidate), "-version"], timeout=10)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"{setting} cannot execute {program}: {candidate} ({exc})") from exc
    output = (checked.stdout + checked.stderr).decode("utf-8", "replace")
    if checked.returncode != 0 or not re.search(rf"(?im)^{re.escape(program)} version\s", output):
        raise RuntimeError(f"{setting} is not a working {program} executable: {candidate}")
    return str(candidate.resolve())


def environment_executable(program: str) -> str | None:
    setting = f"VIDEO_REVIEW_{program.upper()}"
    if setting not in os.environ:
        return None
    return validate_executable(os.environ[setting], program, setting)


def find_ffmpeg() -> str:
    override = environment_executable("ffmpeg")
    if override is not None:
        return override
    found = shutil.which("ffmpeg")
    if found:
        return str(Path(found).resolve())
    try:
        optional_runtime = importlib.import_module("imageio_ffmpeg")
    except ImportError as exc:
        raise RuntimeError("FFmpeg was not found. Set VIDEO_REVIEW_FFMPEG to an absolute executable path or add FFmpeg to PATH.") from exc
    return validate_executable(optional_runtime.get_ffmpeg_exe(), "ffmpeg", "Optional imageio_ffmpeg runtime")


def find_ffprobe(ffmpeg_exe: str) -> str | None:
    override = environment_executable("ffprobe")
    if override is not None:
        return override
    found = shutil.which("ffprobe")
    if found:
        return str(Path(found).resolve())
    sibling = Path(ffmpeg_exe).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe")
    return str(sibling.resolve()) if sibling.is_file() else None


def parse_fraction(value: str | None) -> float | None:
    if not value:
        return None
    if "/" in value:
        num, _, den = value.partition("/")
        try:
            return float(num) / float(den) if float(den) else None
        except ValueError:
            return None
    try:
        return float(value)
    except ValueError:
        return None


def probe_ffprobe(ffprobe: str, video: Path) -> dict | None:
    result = run(
        [ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)]
    )
    if result.returncode != 0:
        return None
    try:
        data = json.loads(result.stdout.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return None

    fmt = data.get("format") or {}
    streams = data.get("streams") or []
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if video_stream is None:
        return None
    has_audio = any(s.get("codec_type") == "audio" for s in streams)

    start_time = optional_float(fmt.get("start_time"))
    video_start = optional_float(video_stream.get("start_time"))
    if start_time is None:
        start_time = video_start if video_start is not None else 0.0
    video_duration = optional_float(video_stream.get("duration"))
    duration = optional_float(fmt.get("duration"))
    if video_duration is not None:
        duration = (video_start if video_start is not None else start_time) + video_duration - start_time
    if not duration or duration <= 0:
        return None

    width = video_stream.get("width") if video_stream else None
    height = video_stream.get("height") if video_stream else None
    fps = parse_fraction((video_stream or {}).get("avg_frame_rate"))
    if not fps:
        fps = parse_fraction((video_stream or {}).get("r_frame_rate"))

    rotation = 0
    for side in (video_stream or {}).get("side_data_list") or []:
        if "rotation" in side:
            try:
                rotation = int(float(side["rotation"]))
            except (TypeError, ValueError):
                pass
    if not rotation:
        raw = ((video_stream or {}).get("tags") or {}).get("rotate")
        if raw:
            try:
                rotation = int(float(raw))
            except (TypeError, ValueError):
                pass

    return {
        "duration_seconds": round(duration, 3),
        "start_time": start_time,
        "codec": (video_stream or {}).get("codec_name"),
        "width": int(width) if width else None,
        "height": int(height) if height else None,
        "fps": round(fps, 3) if fps else None,
        "rotation": rotation,
        "has_audio": has_audio,
    }


def probe_ffmpeg(ffmpeg: str, video: Path) -> dict:
    result = run([ffmpeg, "-hide_banner", "-i", str(video)])
    text = result.stderr.decode("utf-8", "replace")

    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if not match:
        raise RuntimeError("Could not determine video duration from FFmpeg output.")
    duration = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))
    if duration <= 0:
        raise RuntimeError("Video duration is zero.")

    video_line = next((line.strip() for line in text.splitlines() if "Video:" in line), "")
    if not video_line:
        raise RuntimeError("Input does not contain a video stream.")
    codec_match = re.search(r"Video:\s*([^,\s]+)", video_line)
    size_match = re.search(r"(?<!\d)(\d{2,5})x(\d{2,5})(?!\d)", video_line)
    fps_match = re.search(r"([\d.]+)\s*fps\b", video_line)
    start_match = re.search(r"\bstart:\s*(-?[\d.]+)", text)

    return {
        "duration_seconds": round(duration, 3),
        "start_time": float(start_match.group(1)) if start_match else 0.0,
        "codec": codec_match.group(1) if codec_match else None,
        "width": int(size_match.group(1)) if size_match else None,
        "height": int(size_match.group(2)) if size_match else None,
        "fps": float(fps_match.group(1)) if fps_match else None,
        "rotation": None,
        "has_audio": "Audio:" in text,
    }


def evenly_spaced(start: float, end: float, count: int) -> list[float]:
    span = max(0.0, end - start)
    if count <= 1:
        return [start + span / 2]
    edge = min(0.2, span * 0.01)
    usable = max(0.0, span - edge * 2)
    return [start + edge + usable * i / (count - 1) for i in range(count)]


def scene_times(ffmpeg: str, video: Path, start: float, end: float, start_time: float = 0.0) -> list[float]:
    length = end - start
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "info", "-copyts"]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-t", f"{length:.3f}", "-i", str(video)]
    cmd += [
        "-map", "0:v:0", "-an",
        "-vf",
        "scale=320:-2,select='gt(scene,0.3)',showinfo",
        "-fps_mode",
        "vfr",
        "-f",
        "null",
        "-",
    ]
    result = run(cmd, timeout=SCENE_TIMEOUT, capture_stdout=False)
    text = result.stderr.decode("utf-8", "replace")
    if result.returncode != 0:
        raise RuntimeError(f"Scene detection failed (FFmpeg exit {result.returncode}).")
    times = parse_showinfo_times(text)
    return sorted(t - start_time for t in times if start - 0.000001 <= t - start_time <= end + 0.000001)


def farthest_pick(times: list[float], count: int) -> list[float]:
    if len(times) <= count:
        return times
    selected = [0]
    while len(selected) < count:
        best_index, best_distance = -1, -1.0
        for index, value in enumerate(times):
            if index in selected:
                continue
            distance = min(abs(value - times[j]) for j in selected)
            if distance > best_distance:
                best_distance, best_index = distance, index
        selected.append(best_index)
    return sorted(times[index] for index in selected)


def pick_times(scene: list[float], start: float, end: float, count: int) -> list[float]:
    # Scene cuts win over grid points: keep every cut, fill the gaps evenly.
    cuts: list[float] = []
    for value in sorted({round(value, 3) for value in scene}):
        if start <= value <= end and (not cuts or value - cuts[-1] >= MIN_GAP):
            cuts.append(value)
    if not cuts:
        return evenly_spaced(start, end, count)
    if len(cuts) >= count:
        return farthest_pick(cuts, count)

    pool = list(cuts)
    for value in evenly_spaced(start, end, max(count * 4, 16)):
        if all(abs(value - chosen) >= MIN_GAP for chosen in pool):
            pool.append(round(value, 3))
    pool.sort()

    selected = list(cuts)
    while len(selected) < count:
        best, best_distance = None, -1.0
        for value in pool:
            if value in selected:
                continue
            distance = min(abs(value - chosen) for chosen in selected)
            if distance > best_distance:
                best_distance, best = distance, value
        if best is None:
            break
        selected.append(best)
    return sorted(selected)


def parse_showinfo_times(text: str) -> list[float]:
    pattern = r"\bpts_time:([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)"
    return [float(match.group(1)) for match in re.finditer(pattern, text)]


def extract_last_frame(ffmpeg: str, video: Path, second: float, width: int,
                       end_source_pts: float | None = None) -> tuple[Image.Image, float]:
    """Decode a short tail, retaining its final image and actual source PTS.

    Widen only when the tail contains no frames, as can happen with sparse VFR.
    The image is overwritten on disk so memory does not grow with the tail.
    """
    lookback = 1.0
    with tempfile.TemporaryDirectory(prefix="video-review-tail-") as temporary:
        target = Path(temporary) / "last.png"
        while True:
            seek = max(0.0, second - lookback)
            command = [
                ffmpeg, "-hide_banner", "-loglevel", "info", "-copyts",
                "-ss", f"{seek:.6f}"]
            if end_source_pts is not None:
                command += ["-t", f"{second - seek + 1.0:.6f}"]
            selection = (f",select='lte(t,{end_source_pts + 0.000001:.6f})'"
                         if end_source_pts is not None else "")
            command += ["-i", str(video), "-map", "0:v:0", "-an",
                "-vf", f"scale={width}:-2:flags=lanczos{selection},showinfo",
                "-fps_mode", "passthrough", "-update", "1", "-y", str(target),
            ]
            target.unlink(missing_ok=True)
            result = run(command, timeout=SCENE_TIMEOUT)
            log = result.stderr.decode("utf-8", "replace")
            if result.returncode != 0:
                raise RuntimeError(f"Last-frame extraction failed (FFmpeg exit {result.returncode}).")
            pts = parse_showinfo_times(log)
            if target.is_file() and pts:
                with Image.open(target) as frame:
                    return frame.convert("RGB"), pts[-1]
            if seek == 0.0:
                raise RuntimeError("Video contains no decodable frames within the requested time boundary.")
            lookback *= 2


def extract_frame(ffmpeg: str, video: Path, second: float, width: int) -> tuple[Image.Image, float]:
    """Return the decoded image and its original PTS, never the requested time."""
    result = run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "info",
            "-copyts",
            "-ss",
            f"{second:.6f}",
            "-i",
            str(video),
            "-map",
            "0:v:0",
            "-an",
            "-frames:v",
            "1",
            "-vf",
            f"scale={width}:-2:flags=lanczos,showinfo",
            "-fps_mode", "passthrough",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "pipe:1",
        ]
    )
    log = result.stderr.decode("utf-8", "replace")
    if result.returncode != 0:
        raise RuntimeError(f"Frame extraction failed at {second:.3f}s (FFmpeg exit {result.returncode}).")
    if not result.stdout:
        return extract_last_frame(ffmpeg, video, second, width)
    pts = parse_showinfo_times(log)
    if not pts:
        raise RuntimeError(f"FFmpeg did not report the extracted frame PTS at {second:.3f}s.")
    with Image.open(io.BytesIO(result.stdout)) as frame:
        return frame.convert("RGB"), pts[0]


def load_font(size: int) -> ImageFont.ImageFont:
    font_root = Path(os.environ.get("SystemRoot") or os.environ.get("WINDIR") or "C:/Windows") / "Fonts"
    for candidate in (
        font_root / "msyh.ttc",
        font_root / "simhei.ttf",
        font_root / "arial.ttf",
    ):
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def timestamp_label(second: float) -> str:
    minutes = int(second // 60)
    seconds = second - minutes * 60
    return f"{minutes:02d}:{seconds:05.2f}"


def make_contact_sheet(frames: list[Image.Image], times: list[float], title: str, duration: float, tile_width: int) -> Image.Image:
    resized = []
    for frame in frames:
        height = max(2, round(frame.height * tile_width / frame.width / 2) * 2)
        resized.append(frame.resize((tile_width, height), Image.LANCZOS))

    count = len(resized)
    columns = max(1, math.ceil(math.sqrt(count)))
    rows = math.ceil(count / columns)
    tile_height = max(frame.height for frame in resized)
    label_height = 28
    header_height = 40
    gap = 6
    sheet_width = columns * tile_width + (columns + 1) * gap
    sheet_height = header_height + rows * (tile_height + label_height) + (rows + 1) * gap
    sheet = Image.new("RGB", (sheet_width, sheet_height), "#111111")
    draw = ImageDraw.Draw(sheet)
    title_font = load_font(18)
    label_font = load_font(15)
    draw.text((gap, 9), f"{title} | {duration:.2f}s | {count} samples", fill="white", font=title_font)

    for index, (frame, second) in enumerate(zip(resized, times)):
        row, column = divmod(index, columns)
        x = gap + column * (tile_width + gap)
        y = header_height + gap + row * (tile_height + label_height + gap)
        if frame.height != tile_height:
            canvas = Image.new("RGB", (tile_width, tile_height), "black")
            canvas.paste(frame, (0, (tile_height - frame.height) // 2))
            frame = canvas
        sheet.paste(frame, (x, y))
        draw.rectangle((x, y + tile_height, x + tile_width, y + tile_height + label_height), fill="#111111")
        draw.text((x + 8, y + tile_height + 5), timestamp_label(second), fill="white", font=label_font)
    return sheet


def parse_range(value: str | None, duration: float) -> tuple[float, float]:
    if not value:
        return 0.0, duration
    start_request, end_request = parse_range_request(value)
    start = 0.0 if start_request is None else start_request
    end = duration if end_request is None else end_request
    start = max(0.0, start)
    end = min(duration, end)
    if end <= start:
        raise ValueError("--range end must be greater than start.")
    return start, end


def parse_range_request(value: str | None):
    if value is None:
        return None, None
    parts = value.split(":")
    if len(parts) != 2:
        raise ValueError("--range must be start:end in seconds.")
    return tuple(finite_float(part, "--range time") if part.strip() else None for part in parts)


def read_cache(output_dir: Path, cache_key: str, hd: bool) -> dict | None:
    try:
        cached = json.loads((output_dir / "metadata.json").read_text(encoding="utf-8"))
        if not isinstance(cached, dict):
            return None
        if cached.get("tool_revision") != TOOL_REVISION or cached.get("cache_key") != cache_key:
            return None
        if cached.get("error") is not None or not isinstance(cached.get("warnings"), list):
            return None
        records = cached["frames"]
        if not 1 <= len(records) <= MAX_SAMPLES or cached["params"]["samples"] != len(records):
            return None
        expected_sheets = [output_dir / "contact-sheet.jpg"]
        if hd:
            expected_sheets.append(output_dir / "contact-sheet@hd.jpg")
        if cached["contact_sheets"] != [str(path) for path in expected_sheets]:
            return None
        paths = expected_sheets + [output_dir / "frames" / f"{i:03d}.jpg" for i in range(len(records))]
        for index, record in enumerate(records):
            if record["path"] != str(paths[len(expected_sheets) + index]):
                return None
            for key in ("t", "source_pts", "requested_t"):
                finite_float(record[key], key)
        for path in paths:
            if not path.is_file() or not path.stat().st_size:
                return None
            with Image.open(path) as image:
                image.verify()
        return cached
    except (OSError, ValueError, KeyError, TypeError, SyntaxError):
        return None


def atomic_write_json(path: Path, data: dict):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix="metadata-", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


class WindowsAudioJob:
    """Own only this audio worker's process tree; closing the handle kills it."""

    def __init__(self):
        # Keep platform APIs off the default visual-only path.
        import ctypes
        from ctypes import wintypes

        class BasicLimits(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64),
                        ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD),
                        ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t),
                        ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t),
                        ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]

        class IoCounters(ctypes.Structure):
            _fields_ = [(name, ctypes.c_uint64) for name in
                        ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                         "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class ExtendedLimits(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BasicLimits), ("IoInfo", IoCounters),
                        ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]

        self.ctypes = ctypes
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        self.kernel.CreateJobObjectW.restype = wintypes.HANDLE
        self.kernel.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                                        ctypes.c_void_p, wintypes.DWORD]
        self.kernel.SetInformationJobObject.restype = wintypes.BOOL
        self.kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        self.kernel.AssignProcessToJobObject.restype = wintypes.BOOL
        self.kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        self.kernel.CloseHandle.restype = wintypes.BOOL
        self.handle = self.kernel.CreateJobObjectW(None, None)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        limits = ExtendedLimits()
        limits.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not self.kernel.SetInformationJobObject(self.handle, 9, ctypes.byref(limits),
                                                   ctypes.sizeof(limits)):
            error = ctypes.WinError(ctypes.get_last_error())
            self.kernel.CloseHandle(self.handle)
            self.handle = None
            raise error

    def assign(self, process):
        # Popen already owns this handle; do not reopen or enumerate processes by PID.
        if not self.kernel.AssignProcessToJobObject(self.handle, int(process._handle)):
            raise self.ctypes.WinError(self.ctypes.get_last_error())

    def close(self):
        if self.handle:
            if not self.kernel.CloseHandle(self.handle):
                raise self.ctypes.WinError(self.ctypes.get_last_error())
            self.handle = None


def start_audio_job(args, media, ffmpeg, ffprobe, start, end, output_dir):
    if args.audio == "off":
        return None
    request = dict(video=str(args.video.expanduser().resolve()), mode=args.audio,
                   ffmpeg=ffmpeg, ffprobe=ffprobe, media_start=media["start_time"],
                   start=start, end=end, output_dir=str(output_dir), stream=args.audio_stream,
                   language=args.audio_language, source=str(args.audio_source.resolve()) if args.audio_source else None,
                   source_offset=args.audio_offset, use_cache=args.out is None)
    worker = str(Path(__file__).with_name("audio_review.py"))
    arguments = [worker, "--request-json", json.dumps(request, ensure_ascii=False, allow_nan=False)]
    job = None
    process = None
    try:
        if os.name == "nt":
            job = WindowsAudioJob()
            # The worker cannot import audio code or spawn children before job assignment.
            gate = ("import os,sys,runpy; "
                    "token=sys.stdin.buffer.read(1); "
                    "sys.exit(125) if token != b'G' else None; "
                    "script=sys.argv[1]; sys.argv=sys.argv[1:]; "
                    "sys.path.insert(0,os.path.dirname(script)); "
                    "runpy.run_path(script,run_name='__main__')")
            command = [sys.executable, "-E", "-B", "-c", gate, *arguments]
        else:
            command = [sys.executable, "-E", "-B", *arguments]
        process = subprocess.Popen(command, stdin=subprocess.PIPE if job else None,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        process._video_review_job = job
        ACTIVE_AUDIO.append(process)
        if job:
            job.assign(process)
            process.stdin.write(b"G")
            process.stdin.flush()
            process.stdin.close()
            process.stdin = None  # communicate() must not flush a closed startup pipe.
        return process
    except BaseException as exc:
        if process is not None:
            stop_audio(process)
        elif job is not None:
            try:
                job.close()
            except Exception:
                pass  # Preserve the startup exception; no worker exists yet.
        if isinstance(exc, Exception):
            raise RuntimeError(f"Audio worker could not start with managed process cleanup: {exc}") from exc
        raise


def stop_audio(process):
    warnings = []
    job = getattr(process, "_video_review_job", None)
    if job is not None:
        try:
            # Close even when the worker exited: it may have left a descendant alive.
            job.close()
        except Exception as exc:
            warnings.append(f"Could not close the audio process job: {exc}")
    try:
        if process.poll() is None:
            # Also handles a worker whose job assignment failed while it waited at the gate.
            process.kill() if os.name == "nt" else process.terminate()
        process.wait(timeout=3)
    except Exception as exc:
        warnings.append(f"Could not finish audio worker cleanup: {exc}")
    finally:
        if process in ACTIVE_AUDIO:
            ACTIVE_AUDIO.remove(process)
        for pipe in (process.stdin, process.stdout, process.stderr):
            if pipe is not None:
                try:
                    pipe.close()
                except Exception as exc:
                    warnings.append(f"Could not close an audio worker pipe: {exc}")
    if warnings:
        try:
            print("\n".join(warnings), file=sys.stderr)
        except Exception:
            pass  # Cleanup diagnostics must never replace the original visual/audio error.
    return warnings


def emit_result(result, audio_job, began, output_dir):
    if audio_job is not None:
        try:
            from audio_review import attach_audio
            stdout, stderr = audio_job.communicate(timeout=150)
            if audio_job.returncode:
                raise RuntimeError((stdout + stderr).decode("utf-8", "replace")[-1600:])
            audio = json.loads(stdout.decode("utf-8"))
        except Exception as exc:
            audio = {"status": "error", "speech": None, "warnings": [str(exc)], "error": str(exc)}
        finally:
            cleanup_warnings = stop_audio(audio_job)
        audio.setdefault("warnings", []).extend(cleanup_warnings)
        result = attach_audio(result, audio)
        result["review_result_path"] = str(output_dir / "review-result.json")
    result["processing_seconds"] = round(time.perf_counter() - began, 4)
    if audio_job is not None:
        atomic_write_json(output_dir / "review-result.json", result)
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 2 if result["warnings"] else 0


def main() -> int:
    began = time.perf_counter()
    parser = JsonArgumentParser(description="Token-efficient local video inspection.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--mode", choices=["hybrid", "uniform"], default="hybrid")
    parser.add_argument("--samples", type=int, default=DEFAULT_SAMPLES)
    parser.add_argument("--at", help="Comma-separated exact times in seconds; overrides --mode/--samples.")
    parser.add_argument("--range", help="Limit the sampling window, start:end in seconds.")
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    parser.add_argument("--hd", action="store_true", help="Also write a 1280px contact sheet.")
    parser.add_argument("--out", type=Path, help="Output directory; bypasses the cache.")
    parser.add_argument("--json", action="store_true", help="Accepted for compatibility; stdout is always JSON.")
    parser.add_argument("--audio", choices=["off", "speech"], default="off",
                        help="Optional local speech transcription; default off keeps the visual path lightweight.")
    parser.add_argument("--audio-stream", type=int, help="Audio stream ordinal, starting at 0.")
    parser.add_argument("--audio-language", default="zh", help="Speech language code, or auto; default zh.")
    parser.add_argument("--audio-source", type=Path, help="Optional user-supplied aligned audio/stem file.")
    parser.add_argument("--audio-offset", type=float, default=0.0,
                        help="Video second corresponding to separate audio source zero; default 0.")
    args = parser.parse_args()
    args.audio_offset = finite_float(args.audio_offset, "--audio-offset")
    if args.audio_stream is not None and args.audio_stream < 0:
        raise ValueError("--audio-stream must be a nonnegative ordinal.")
    if not re.fullmatch(r"auto|[a-z]{2,3}", args.audio_language):
        raise ValueError("--audio-language must be a lower-case language code or auto.")
    if args.audio_offset and args.audio_source is None:
        raise ValueError("--audio-offset applies only to --audio-source.")
    if args.audio == "off" and (args.audio_source is not None or args.audio_stream is not None):
        raise ValueError("Select --audio speech when providing an audio source/stream.")

    video = args.video.expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    if not (1 <= args.samples <= MAX_SAMPLES):
        raise ValueError(f"--samples must be between 1 and {MAX_SAMPLES}.")
    if not (160 <= args.width <= 1920):
        raise ValueError("--width must be between 160 and 1920.")

    # Explicit bad configuration must fail even when a media result is cached.
    # Reuse valid overrides below rather than executing the version check twice.
    ffmpeg_override = environment_executable("ffmpeg")
    ffprobe_override = environment_executable("ffprobe")

    range_request = parse_range_request(args.range)
    at_request = None
    if args.at is not None:
        at_request = [finite_float(value.strip(), "--at time") for value in args.at.split(",") if value.strip()]
        if not 1 <= len(at_request) <= MAX_SAMPLES:
            raise ValueError(f"--at must contain between 1 and {MAX_SAMPLES} times.")
    stat = video.stat()
    implementation_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    request = {
        "tool_revision": TOOL_REVISION, "schema_version": SCHEMA_VERSION,
        "implementation_sha256": implementation_hash,
        "runtime_overrides": {"ffmpeg": ffmpeg_override, "ffprobe": ffprobe_override},
        "source": str(video), "size": stat.st_size, "mtime_ns": stat.st_mtime_ns,
        "mode": args.mode, "samples": args.samples, "at": at_request,
        "range": range_request if args.range is not None else None,
        "width": args.width, "hd": bool(args.hd),
    }
    cache_key = hashlib.sha256(json.dumps(request, sort_keys=True, allow_nan=False).encode("utf-8")).hexdigest()[:24]
    use_cache = args.out is None
    output_dir = (Path.home() / ".codex" / "cache" / "video-review" / cache_key
                  if use_cache else args.out.expanduser().resolve())
    if use_cache:
        cached = read_cache(output_dir, cache_key, args.hd)
        if cached is not None:
            audio_job = None
            if args.audio != "off":
                cached_ffmpeg = ffmpeg_override or find_ffmpeg()
                cached_ffprobe = ffprobe_override or find_ffprobe(cached_ffmpeg)
                cached_start, cached_end = parse_range(args.range, cached["media"]["duration_seconds"])
                audio_job = start_audio_job(args, cached["media"], cached_ffmpeg, cached_ffprobe,
                                            cached_start, cached_end, output_dir)
            return emit_result(cached, audio_job, began, output_dir)

    ffmpeg = ffmpeg_override or find_ffmpeg()
    warnings: list[str] = []

    ffprobe = ffprobe_override or find_ffprobe(ffmpeg)
    try:
        media = probe_ffprobe(ffprobe, video) if ffprobe else None
    except OSError:
        media = None
    if media is None:
        if ffprobe:
            warnings.append("ffprobe failed; fell back to parsing ffmpeg -i output.")
        else:
            warnings.append("ffprobe not found; fell back to parsing ffmpeg -i output.")
        media = probe_ffmpeg(ffmpeg, video)

    duration = float(media["duration_seconds"])
    source_start = float(media["start_time"])
    start, end = parse_range(args.range, duration)
    audio_job = start_audio_job(args, media, ffmpeg, ffprobe, start, end, output_dir)

    if at_request is not None:
        requested_times = at_request
        times = [min(max(start, value), end) for value in at_request]
        mode = "at"
    elif args.mode == "uniform":
        times = evenly_spaced(start, end, args.samples)
        mode = "uniform"
    else:
        try:
            scene = scene_times(ffmpeg, video, start, end, source_start)
        except subprocess.TimeoutExpired:
            scene = []
            warnings.append(f"Scene detection exceeded {SCENE_TIMEOUT}s; fell back to uniform sampling.")
        except (RuntimeError, OSError) as exc:
            scene = []
            warnings.append(f"{exc} Fell back to uniform sampling.")
        if not scene:
            if not any("uniform sampling" in warning for warning in warnings):
                warnings.append("Scene detection returned no cuts; uniform sampling used.")
        times = pick_times(scene, start, end, args.samples)
        mode = "hybrid"

    if at_request is None:
        requested_times = list(times)
    extract_width = max(args.width, HD_WIDTH) if args.hd else args.width
    output_dir.mkdir(parents=True, exist_ok=True)

    sheet_path = output_dir / "contact-sheet.jpg"
    hd_sheet_path = output_dir / "contact-sheet@hd.jpg"
    metadata_path = output_dir / "metadata.json"
    frames_dir = output_dir / "frames"
    frames_dir.mkdir(exist_ok=True)
    frames: list[Image.Image] = []
    frame_records = []
    actual_times = []
    for index, second in enumerate(times):
        frame, source_pts = extract_frame(ffmpeg, video, second, extract_width)
        actual_time = source_pts - source_start
        if args.range and actual_time > end + 0.000001:
            frame, source_pts = extract_last_frame(ffmpeg, video, end, extract_width, source_start + end)
            actual_time = source_pts - source_start
        if args.range and actual_time < start - 0.000001:
            raise RuntimeError("The requested --range contains no decodable video frame.")
        if abs(actual_time) < 0.000001:
            actual_time = 0.0
        actual_times.append(actual_time)
        frames.append(frame)
        frame_path = frames_dir / f"{index:03d}.jpg"
        frame.save(frame_path, quality=92, optimize=True)
        frame_records.append({"t": round(actual_time, 6), "source_pts": round(source_pts, 6),
                              "requested_t": round(requested_times[index], 6), "path": str(frame_path)})

    sheet = make_contact_sheet(frames, actual_times, video.name, duration, args.width)
    sheet.save(sheet_path, quality=90, optimize=True)
    sheet_paths = [str(sheet_path)]
    if args.hd:
        hd_sheet = make_contact_sheet(frames, actual_times, video.name, duration, HD_WIDTH)
        hd_sheet.save(hd_sheet_path, quality=90, optimize=True)
        sheet_paths.append(str(hd_sheet_path))

    result = {
        "version": SCHEMA_VERSION,
        "tool_revision": TOOL_REVISION,
        "implementation_sha256": implementation_hash,
        "cache_key": cache_key,
        "source": str(video),
        "media": media,
        "params": {
            "mode": mode,
            "samples": len(times),
            "range": [round(start, 3), round(end, 3)] if args.range else None,
            "width": args.width,
            "hd": bool(args.hd),
        },
        "frames": frame_records,
        "contact_sheets": sheet_paths,
        "audio": {"status": "off", "speech": None},
        "warnings": warnings,
        "error": None,
    }
    final_stat = video.stat()
    if (final_stat.st_size, final_stat.st_mtime_ns) != (stat.st_size, stat.st_mtime_ns):
        raise RuntimeError("Input video changed during inspection; result was not cached.")
    atomic_write_json(metadata_path, result)
    return emit_result(result, audio_job, began, output_dir)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:
        payload = {"version": SCHEMA_VERSION, "tool_revision": TOOL_REVISION, "error": str(exc)}
        print(json.dumps(payload, ensure_ascii=False))
        raise SystemExit(1)
    finally:
        for audio_process in list(ACTIVE_AUDIO):
            stop_audio(audio_process)
