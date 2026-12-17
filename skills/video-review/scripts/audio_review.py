"""Optional local audio branch. No audio packages are imported by visual-only runs."""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import tempfile

AUDIO_REVISION = "2.2.4"


def digest_file(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def file_identity(path):
    path = Path(path).resolve(strict=True)
    stat = path.stat()
    if not path.is_file():
        raise ValueError(f"Expected file: {path}")
    return {"path": str(path), "size": stat.st_size, "mtime_ns": stat.st_mtime_ns}


def load_config(mode):
    if mode != "speech":
        raise ValueError(f"Unsupported audio mode: {mode!r}; expected 'speech'.")
    path = Path(os.environ.get("VIDEO_REVIEW_AUDIO_CONFIG", str(Path(__file__).parent.parent / ".runtime" / "audio-config.json")))
    if not path.is_file():
        raise RuntimeError("Audio runtime is not installed. The conversation must run install.ps1 from the complete audio-enabled distribution.")
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    if config.get("schema_version") != 1:
        raise RuntimeError("Unsupported audio runtime configuration.")
    identity = {"config": digest_file(path), "assets": []}
    values = config.get("speech") or {}
    for key in ("executable", "model", "vad_model"):
        if key == "vad_model" and not values.get(key):
            continue
        if not values.get(key):
            raise RuntimeError(f"Missing speech.{key} in audio runtime configuration.")
        identity["assets"].append(file_identity(values[key]))
    for name in ("audio_review.py", "audio_io.py", "speech_whisper.py"):
        module = Path(__file__).with_name(name)
        if module.is_file():
            identity[name] = digest_file(module)
    return config, identity


def _read_cache(directory, key):
    try:
        result = json.loads((directory / "analysis.json").read_text(encoding="utf-8"))
        if result.get("cache_key") != key or result.get("status") not in ("ok", "no_audio"):
            return None
        # Missing/corrupt transcripts or clips must never masquerade as cache hits.
        for record in result.get("artifacts", []):
            path = Path(record["path"])
            if not path.is_file() or path.stat().st_size != record["size"] or digest_file(path) != record["sha256"]:
                return None
        result["cache_hit"] = True
        return result
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _save(directory, result):
    result["artifacts"] = [
        {"path": str(p.resolve()), "size": p.stat().st_size, "sha256": digest_file(p)}
        for p in sorted(directory.rglob("*")) if p.is_file() and p.name not in ("analysis.json", "analysis.pending.json")
    ]
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory,
                                     prefix="analysis-", suffix=".tmp", delete=False) as handle:
        pending = Path(handle.name)
        json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
    try:
        os.replace(pending, directory / "analysis.json")
    finally:
        pending.unlink(missing_ok=True)


class CacheLock:
    """Windows OS file lock; released automatically if the worker is terminated."""
    def __init__(self, path):
        import msvcrt
        self.api = msvcrt
        self.handle = Path(path).open("a+b")
        self.handle.seek(0, 2)
        if not self.handle.tell():
            self.handle.write(b"0")
            self.handle.flush()
        began = time.monotonic()
        while True:
            try:
                self.handle.seek(0)
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() - began > 130:
                    self.handle.close()
                    raise TimeoutError("Another audio analysis still owns this cache entry.")
                time.sleep(0.05)
    def release(self):
        self.handle.seek(0)
        self.api.locking(self.handle.fileno(), self.api.LK_UNLCK, 1)
        self.handle.close()


def _external_origin(ffprobe, source, offset):
    check = subprocess.run([ffprobe, "-v", "error", "-show_format", "-of", "json", str(source)], capture_output=True, timeout=20)
    if check.returncode:
        raise RuntimeError("Could not inspect the supplied separate audio source.")
    value = json.loads(check.stdout).get("format", {}).get("start_time", 0)
    return float(value) - offset


def _speech(extracted, config, directory, language):
    from speech_whisper import transcribe
    values = config["speech"]
    result = transcribe(extracted["speech_path"], values["executable"], values["model"],
                        output_dir=directory / "speech", language=language,
                        threads=int(values.get("threads", 4)), timeout=120,
                        vad_model=values.get("vad_model"),
                        scratch_root=Path(__file__).resolve().parent.parent / ".runtime")
    offset = extracted["time_offset_seconds"]
    for row in result.get("segments", []):
        row["input_wav_start"] = row["start"]
        row["input_wav_end"] = row["end"]
        for key in ("asr_raw_start", "asr_raw_end", "speech_activity_support"):
            if key in row:
                row["input_wav_" + key] = row.pop(key)
        row["start"] = round(row["start"] + offset, 3)
        row["end"] = round(row["end"] + offset, 3)
    result["time_basis"] = "video_playback_zero"
    result["input_wav_time_basis"] = "input_wav_zero"
    result["input_wav_to_video_offset_seconds"] = offset
    if "speech_activity_intervals" in result:
        result["input_wav_speech_activity_intervals"] = result.pop("speech_activity_intervals")
    result["evidence"] = "automatic_speech_recognition_unreviewed"
    result["model_sha256"] = values.get("model_sha256")
    return result


def review_audio(video, *, mode, ffmpeg, ffprobe, media_start, start, end, output_dir,
                 stream=None, language="zh", source=None, source_offset=0.0, use_cache=True):
    began = time.perf_counter()
    lock = None
    result = {"status": "error", "mode": mode, "speech": None, "warnings": [],
              "revision": AUDIO_REVISION, "cache_hit": False}
    try:
        if not ffprobe:
            raise RuntimeError("Audio review requires ffprobe to select streams and preserve the video timeline.")
        if end - start > 60.001:
            raise ValueError("This short-video audio branch supports a window up to 60 seconds; use --range for a longer source.")
        config, runtime_identity = load_config(mode)
        selected = Path(source or video).resolve(strict=True)
        source_identity = file_identity(selected)
        request = {"revision": AUDIO_REVISION, "source": source_identity, "video": file_identity(video),
                   "start": start, "end": end, "mode": mode, "language": language,
                   "stream": stream, "offset": source_offset, "runtime": runtime_identity}
        key = hashlib.sha256(json.dumps(request, sort_keys=True, allow_nan=False).encode()).hexdigest()[:24]
        directory = Path(output_dir) / ("audio-" + key)
        result["cache_key"] = key
        directory.mkdir(parents=True, exist_ok=True)
        lock = CacheLock(Path(output_dir) / ("audio-" + key + ".lock"))
        if use_cache:
            cached = _read_cache(directory, key)
            if cached:
                cached["lookup_seconds"] = round(time.perf_counter() - began, 4)
                return cached
        from audio_io import extract_audio
        origin = _external_origin(ffprobe, selected, source_offset) if source else media_start
        extracted = extract_audio(selected, ffmpeg=ffmpeg, ffprobe=ffprobe, media_start=origin,
                                  start=start, end=end, out_dir=directory, audio_stream=stream)
        result["input"] = extracted
        result["warnings"].extend(extracted.get("warnings", []))
        if extracted["status"] == "no_audio":
            result["status"] = "no_audio"
        else:
            try:
                result["speech"] = _speech(extracted, config, directory, language)
                result["status"] = "ok"
            except Exception as exc:
                result["speech"] = {"status": "error", "error": str(exc)}
                result["status"] = "error"
                result["warnings"].append(f"speech: {exc}")
        if file_identity(selected) != source_identity:
            raise RuntimeError("Audio source changed during analysis; result was not cached.")
        result["elapsed_seconds"] = round(time.perf_counter() - began, 4)
        result["analysis_path"] = str(directory / "analysis.json")
        if result["status"] in ("ok", "no_audio"):
            _save(directory, result)
        return result
    except Exception as exc:
        result["status"] = "error"
        result["error"] = str(exc)
        result["warnings"].append(str(exc))
        result["elapsed_seconds"] = round(time.perf_counter() - began, 4)
        return result
    finally:
        if lock is not None:
            lock.release()


def attach_audio(visual, audio):
    result = copy.deepcopy(visual)
    result["audio"] = audio
    result["tool_revision"] = AUDIO_REVISION
    for warning in audio.get("warnings", []):
        result["warnings"].append("Audio: " + warning)
    if audio.get("status") == "no_audio":
        result["warnings"].append("The selected source has no audio stream.")
    return result


if __name__ == "__main__":
    import argparse
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--request-json", required=True)
    args = parser.parse_args()
    print(json.dumps(review_audio(**json.loads(args.request_json)), ensure_ascii=False, allow_nan=False))
