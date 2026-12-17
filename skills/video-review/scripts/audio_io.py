"""Extract model inputs on the video's playback timeline, using stdlib + FFmpeg.

The reference is a derived, 48 kHz PCM copy that preserves channels, not an
unaltered original. Timestamp gaps become silence instead of being concatenated.
"""
from __future__ import annotations

import array
import json
import math
import operator
from pathlib import Path
import subprocess
import sys
import time
import wave


class AudioExtractionError(RuntimeError):
    pass


def _run(command, *, timeout=90):
    try:
        proc = subprocess.run([str(x) for x in command], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AudioExtractionError(f"Audio command failed: {exc}") from exc
    if proc.returncode:
        detail = proc.stderr.decode("utf-8", "replace")[-5000:]
        raise AudioExtractionError(f"Audio command exited {proc.returncode}: {detail}")
    return proc


def inspect_audio(video, ffprobe):
    raw = _run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", video])
    try:
        result = json.loads(raw.stdout)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise AudioExtractionError("ffprobe returned invalid audio metadata.") from exc
    streams = []
    for stream in result.get("streams", []):
        if stream.get("codec_type") == "audio":
            streams.append({
                "audio_index": len(streams), "stream_index": stream.get("index"),
                "codec": stream.get("codec_name"),
                "sample_rate": stream.get("sample_rate"),
                "channels": stream.get("channels"),
                "channel_layout": stream.get("channel_layout"),
                "source_start_time": stream.get("start_time"),
                "duration_seconds": stream.get("duration"),
                "language": (stream.get("tags") or {}).get("language"),
                "title": (stream.get("tags") or {}).get("title"),
            })
    return streams


def _wave_info(path):
    with wave.open(str(path), "rb") as wav:
        return {"channels": wav.getnchannels(), "sample_rate": wav.getframerate(),
                "frames": wav.getnframes(), "sample_width": wav.getsampwidth()}


def _write_silence(path, channels, sample_rate, frames):
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        remaining = frames
        while remaining:
            count = min(remaining, sample_rate)
            wav.writeframesraw(bytes(count * channels * 2))
            remaining -= count


def _mono_strategy(reference):
    with wave.open(str(reference), "rb") as wav:
        channels = wav.getnchannels()
        if wav.getsampwidth() != 2:
            raise AudioExtractionError("Expected a 16-bit PCM reference.")
        samples = array.array("h", wav.readframes(wav.getnframes()))
    if sys.byteorder != "little":
        samples.byteswap()
    if channels == 1:
        return "identity", "c0", [], None
    values = [samples[c::channels] for c in range(channels)]
    energies = [sum(map(operator.mul, v, v)) for v in values]
    total_energy = sum(energies)
    mixed_energy = sum(sum(frame) ** 2 for frame in zip(*values)) / (channels * channels)
    expected_energy = total_energy / channels
    # A tenfold loss relative to average channel power indicates destructive
    # cancellation, not simply the normal attenuation of an equal-weight mix.
    if expected_energy and mixed_energy < expected_energy * 0.1:
        chosen = max(range(channels), key=lambda c: energies[c])
        warning = (f"Equal-weight mono mixing would strongly cancel the channels; "
                   f"used channel {chosen} for model inputs. The channel-preserving "
                   "reference remains available; this does not preserve full stereo semantics.")
        return "strongest_channel_cancellation_fallback", f"c{chosen}", [warning], chosen
    expression = "+".join(f"{1.0/channels:.15g}*c{i}" for i in range(channels))
    return "equal_weight_channel_mix", expression, [], None


def extract_audio(video, *, ffmpeg, ffprobe, media_start, start, end, out_dir,
                  audio_stream=None):
    """Return local WAV paths and engine-time-to-video offset in seconds.

    start/end are seconds relative to media_start, the same playback zero used
    by the visual tool. audio_stream is the audio ordinal (not absolute stream
    index); None chooses the first stream and warns if multiple tracks exist.
    No-audio returns status=no_audio. Invalid requests/decoding errors raise.
    """
    began = time.perf_counter()
    video = Path(video).expanduser().resolve()
    out_dir = Path(out_dir).expanduser().resolve()
    if not video.is_file():
        raise AudioExtractionError(f"Input does not exist: {video}")
    try:
        media_start, start, end = (float(x) for x in (media_start, start, end))
    except (TypeError, ValueError) as exc:
        raise AudioExtractionError("Audio times must be finite numbers.") from exc
    if not all(math.isfinite(x) for x in (media_start, start, end)) or start < 0 or end <= start:
        raise AudioExtractionError("Audio range must satisfy 0 <= start < end with finite times.")
    if audio_stream is not None and (not isinstance(audio_stream, int) or isinstance(audio_stream, bool) or audio_stream < 0):
        raise AudioExtractionError("audio_stream must be a nonnegative audio ordinal.")
    streams = inspect_audio(video, ffprobe)
    result = {
        "status": "no_audio", "speech_path": None, "music_path": None,
        "reference_path": None, "time_basis": "video_playback_zero",
        "time_offset_seconds": start, "range_seconds": [start, end],
        "source_media_start_seconds": media_start,
        "stream": None, "available_streams": streams, "warnings": [],
    }
    if not streams:
        result["processing_seconds"] = round(time.perf_counter() - began, 6)
        return result
    ordinal = 0 if audio_stream is None else audio_stream
    if ordinal >= len(streams):
        raise AudioExtractionError(f"Audio stream {ordinal} does not exist; found {len(streams)} audio streams.")
    selected = streams[ordinal]
    result["stream"] = selected
    if audio_stream is None and len(streams) > 1:
        result["warnings"].append(f"Found {len(streams)} audio tracks; selected audio stream 0. Select an explicit audio ordinal if another language/mix is intended.")
    out_dir.mkdir(parents=True, exist_ok=True)
    reference = out_dir / "audio-reference.wav"
    music = out_dir / "audio-music-48k.wav"
    speech = out_dir / "audio-speech-16k.wav"
    if video in (reference, music, speech):
        raise AudioExtractionError("Audio output paths must not overwrite the input.")
    duration = end - start
    target_frames = int(round(duration * 48000))
    if target_frames < 1:
        raise AudioExtractionError("Audio range is shorter than one output sample.")
    filters = (
        f"asetpts=PTS-({media_start:.12g})/TB,"
        "aresample=48000:async=1:min_hard_comp=0.00001:first_pts=0,"
        f"atrim=start={start:.12g}:end={end:.12g},asetpts=PTS-STARTPTS,"
        f"apad=whole_len={target_frames},atrim=end_sample={target_frames}"
    )
    _run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-copyts",
          "-i", video, "-map", f"0:a:{ordinal}", "-vn", "-sn", "-dn", "-af", filters,
          "-c:a", "pcm_s16le", "-ar", "48000", reference])
    try:
        reference_info = _wave_info(reference)
    except (OSError, wave.Error, EOFError) as exc:
        raise AudioExtractionError(f"Invalid decoded reference WAV: {exc}") from exc
    if reference_info["frames"] == 0:
        # atrim can receive no frames when the selected window is wholly after
        # the last decoded frame. Preserve that interval as explicit silence.
        channels = int(selected.get("channels") or 1)
        _write_silence(reference, channels, 48000, target_frames)
        reference_info = _wave_info(reference)
        result["warnings"].append("The selected time window contains no decoded audio samples; model inputs contain silence.")
    if reference_info["frames"] != target_frames:
        raise AudioExtractionError(f"Decoded audio length mismatch: expected {target_frames} samples, got {reference_info['frames']}.")
    strategy, mono_expression, channel_warnings, chosen = _mono_strategy(reference)
    result["warnings"].extend(channel_warnings)
    _run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", reference,
          "-filter_complex", f"[0:a]pan=mono|c0={mono_expression},asplit=2[music][speech]",
          "-map", "[music]", "-c:a", "pcm_s16le", "-ar", "48000", music,
          "-map", "[speech]", "-c:a", "pcm_s16le", "-ar", "16000", speech])
    music_info, speech_info = _wave_info(music), _wave_info(speech)
    if music_info["channels"] != 1 or speech_info["channels"] != 1:
        raise AudioExtractionError("The model inputs are not mono.")
    if music_info["frames"] != target_frames or abs(speech_info["frames"] - round(duration * 16000)) > 1:
        raise AudioExtractionError("The model input timeline length changed during conversion.")
    result.update({
        "status": "ready", "speech_path": str(speech), "music_path": str(music),
        "reference_path": str(reference), "channel_strategy": strategy,
        "selected_fallback_channel": chosen,
        "reference": {**reference_info, "derived": True,
                      "transformations": ["resampled_to_48000_hz", "pcm_s16le", "timestamp_gaps_filled_with_silence", "trimmed_to_requested_video_range"]},
        "speech": speech_info, "music": music_info,
        "processing_seconds": round(time.perf_counter() - began, 6),
    })
    return result
