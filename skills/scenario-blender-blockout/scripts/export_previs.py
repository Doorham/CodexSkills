"""Render a saved Blender scene as a checked H.264 reference clip."""

import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import bpy


AI_LABEL = re.compile(
    r"aigc|ai[\s_-]*generated|generative[\s_-]*ai|c2pa|content[\s_-]*credentials",
    re.IGNORECASE,
)


def check_updream_frame(width, height):
    if not (300 <= width <= 6000 and 300 <= height <= 6000
            and 0.4 <= width / height <= 2.5
            and 409600 <= width * height <= 2086876):
        raise ValueError(
            f"UpDream Seedance reference frame {width}x{height} has {width * height:,} pixels. "
            "Use 409,600–2,086,876 pixels, 300–6000 per edge and ratio 0.4–2.5. "
            "For 3:4 use 1080x1440; keep the intended aspect ratio."
        )


def resolve_tool(name, explicit=None, sibling=None):
    """Respect explicit paths, then look beside a resolved companion and on PATH."""
    candidates = [str(explicit)] if explicit else []
    if not explicit:
        if sibling:
            candidates.append(str(Path(sibling).with_name(name + Path(sibling).suffix)))
        candidates.append(name)
    for candidate in candidates:
        found = shutil.which(candidate)
        if found:
            return found
    raise RuntimeError(f"Cannot find {explicit or name}. Supply --{name} with its executable path.")


def check_audio_signal(path, ffmpeg, seconds):
    """Measure the decoded track across its entire duration, including quiet passages."""
    result = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", str(path),
         "-map", "0:a:0", "-af", "astats=measure_perchannel=none:measure_overall=Peak_level",
         "-f", "null", "-"],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, encoding="utf-8",
        errors="replace", timeout=max(30, seconds),
    )
    peaks = re.findall(r"Peak level dB:\s*([^\s]+)", result.stderr)
    if result.returncode or not peaks:
        raise RuntimeError(f"FFmpeg could not measure the audio track: {result.stderr[-500:]}")
    if not math.isfinite(float(peaks[-1])):
        raise ValueError("The exported track is silent. Check the mix, source files and export range.")


def add_scene_mix(scene, video, output, ffmpeg):
    """Keep the camera picture while mixing the selected scene's timeline audio."""
    wav = video.with_suffix(".wav")
    scene.render.use_sequencer = True
    try:
        result = bpy.ops.sound.mixdown(filepath=str(wav), container="WAV", codec="PCM",
                                        format="S16", check_existing=False)
    finally:
        scene.render.use_sequencer = False
    if "FINISHED" not in result or not wav.is_file():
        raise RuntimeError(f"Could not mix audio for scene {scene.name!r}")
    subprocess.run(
        [ffmpeg, "-nostdin", "-v", "error", "-i", str(video), "-i", str(wav),
         "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(output)],
        check=True,
    )


def inspect_video(path, ffprobe, render, frame_count, audio=False, ffmpeg=None):
    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_format", "-show_streams",
         "-of", "json", str(path)],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    report = json.loads(probe.stdout)
    streams = report["streams"]
    videos = [s for s in streams if s.get("codec_type") == "video"]
    sounds = [s for s in streams if s.get("codec_type") == "audio"]
    if len(videos) != 1 or videos[0].get("codec_name") != "h264":
        raise ValueError("Expected one H.264 video stream")
    if len(sounds) != int(audio) or len(streams) != 1 + int(audio):
        raise ValueError(f"Unexpected stream layout for audio={audio}")
    stream = videos[0]
    expected_size = tuple(size * render.resolution_percentage // 100
                          for size in (render.resolution_x, render.resolution_y))
    if (stream["width"], stream["height"]) != expected_size:
        raise ValueError(f"Expected video size {expected_size}")
    expected_fps = Fraction(render.fps) / Fraction(str(render.fps_base))
    if not math.isclose(Fraction(stream["avg_frame_rate"]), expected_fps, rel_tol=1e-5):
        raise ValueError(f"Expected frame rate {expected_fps}")
    if int(stream["nb_frames"]) != frame_count:
        raise ValueError(f"Expected {frame_count} exported frames")
    seconds = float(frame_count / expected_fps)
    if audio:
        sound = sounds[0]
        if sound.get("codec_name") != "aac" or int(sound.get("channels", 0)) < 1:
            raise ValueError("Expected an AAC audio track")
        # AAC can end on a packet boundary rather than an exact video frame.
        tolerance = max(1 / float(expected_fps), 2048 / int(sound["sample_rate"]))
        if abs(float(sound["duration"]) - seconds) > tolerance:
            raise ValueError("Audio and video durations do not match")
        check_audio_signal(path, resolve_tool("ffmpeg", ffmpeg, ffprobe), seconds)
    for entry in (report["format"], *streams):
        for key, value in entry.get("tags", {}).items():
            if AI_LABEL.search(f"{key} {value}"):
                raise ValueError(f"Unexpected provenance label in metadata key {key!r}")
    return {"width": stream["width"], "height": stream["height"],
            "fps": float(expected_fps), "frames": frame_count,
            "seconds": seconds, "audio": "aac" if audio else None}


def active_strips(editor, start, end):
    """Yield unmuted strips intersecting [start, end), including nested meta strips."""
    if editor is None:
        return
    strips = editor.strips if hasattr(editor, "strips") else editor.sequences
    channels = getattr(editor, "channels", ())
    for strip in strips:
        if strip.mute or (strip.channel < len(channels) and channels[strip.channel].mute):
            continue
        left = strip.left_handle if hasattr(strip, "left_handle") else strip.frame_final_start
        right = strip.right_handle if hasattr(strip, "right_handle") else strip.frame_final_end
        if right <= start or left >= end:
            continue
        if strip.type == "META":
            yield from active_strips(strip, max(left, start), min(right, end))
        else:
            yield strip


def has_sound_source(scene, strips):
    for obj in scene.objects:
        if obj.type == "SPEAKER" and obj.data.sound and not obj.data.muted:
            return True
    for strip in strips:
        if strip.type == "SOUND" and strip.sound:
            return True
        # A scene strip can remap time and mix nested audio. Check its rendered signal.
        if strip.type == "SCENE" and strip.scene:
            return True
    return False


def export_previs(output, scene=None, ffprobe=None, *, source="camera", audio=False,
                  updream=False, ffmpeg=None):
    """Render to a new file, validate it, then publish the requested MP4 path."""
    output = Path(output).resolve()
    if output.suffix.lower() != ".mp4" or AI_LABEL.search(output.stem):
        raise ValueError("Choose an .mp4 filename that identifies the action")
    ffprobe = resolve_tool("ffprobe", ffprobe, ffmpeg)
    if audio:
        ffmpeg = resolve_tool("ffmpeg", ffmpeg, ffprobe)
    if output.exists():
        raise FileExistsError(f"Reference video already exists: {output}")

    scene = scene or bpy.context.scene
    strips = ()
    if source == "edit" or audio:
        strips = list(active_strips(scene.sequence_editor, scene.frame_start, scene.frame_end + 1))
    if source == "edit":
        if not any(strip.type != "SOUND" for strip in strips):
            raise ValueError(f"Scene {scene.name!r} has no enabled picture edit in the export range")
    elif source == "camera":
        if not scene.camera and not any(marker.camera for marker in scene.timeline_markers):
            raise ValueError(f"Scene {scene.name!r} needs a camera or a bound camera marker")
    else:
        raise ValueError(f"Unknown picture source: {source}")
    if audio and not has_sound_source(scene, strips):
        raise ValueError(f"Scene {scene.name!r} has no enabled sound source in the export range")
    render = scene.render
    frame_count = scene.frame_end - scene.frame_start + 1

    if updream:
        percentage = 100 if source == "camera" else render.resolution_percentage
        check_updream_frame(render.resolution_x * percentage // 100,
                            render.resolution_y * percentage // 100)

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".render-", dir=output.parent) as directory:
        temporary = Path(directory) / "preview.mp4"
        if source == "camera":
            render.engine = "BLENDER_WORKBENCH"
            scene.display.shading.color_type = "MATERIAL"
            scene.view_settings.view_transform = "Standard"
            render.resolution_percentage = 100
            render.use_compositing = False
        scene.frame_step = 1
        render.use_stamp = False
        render.use_sequencer = source == "edit"
        if hasattr(render.image_settings, "media_type"):
            render.image_settings.media_type = "VIDEO"
        render.image_settings.file_format = "FFMPEG"
        render.ffmpeg.format = "MPEG4"
        render.ffmpeg.codec = "H264"
        separate_mix = audio and source == "camera"
        render.ffmpeg.audio_codec = "AAC" if audio and not separate_mix else "NONE"
        if hasattr(render.ffmpeg, "use_autosplit"):
            render.ffmpeg.use_autosplit = False
        picture = temporary.with_name("camera.mp4") if separate_mix else temporary
        render.filepath = str(picture)
        # Blender can take the animation frame range from the active window scene
        # even when render(scene=...) names a different editing scene.
        window = bpy.context.window
        previous = window.scene
        try:
            if previous != scene:
                window.scene = scene
            scene.frame_set(scene.frame_start)
            result = bpy.ops.render.render(animation=True, scene=scene.name)
            if "FINISHED" not in result or not picture.is_file():
                raise RuntimeError(f"Blender did not finish exporting the video: {result}")
            if separate_mix:
                add_scene_mix(scene, picture, temporary, ffmpeg)
        finally:
            if previous != scene:
                window.scene = previous
        specs = inspect_video(temporary, ffprobe, render, frame_count, audio, ffmpeg)
        if updream:
            check_updream_frame(specs["width"], specs["height"])
        if os.name == "nt":
            temporary.rename(output)
        else:
            os.link(temporary, output)

    return specs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffprobe", help="Path to ffprobe when it is not on PATH")
    parser.add_argument("--ffmpeg", help="FFmpeg executable for checking the mixed audio signal")
    parser.add_argument("--source", choices=("camera", "edit"), default="camera",
                        help="Picture from the scene cameras or its edited sequencer timeline")
    parser.add_argument("--updream", action="store_true",
                        help="Check UpDream Seedance reference-video dimensions before and after rendering")
    parser.add_argument("--audio", action="store_true", help="Include the scene mix as AAC")
    parser.add_argument("--scene", help="Name of the camera or editing scene in a multi-scene file")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not bpy.data.filepath:
        raise RuntimeError("Open a saved .blend before exporting")
    scene = bpy.context.scene if args.scene is None else bpy.data.scenes.get(args.scene)
    if scene is None:
        parser.error(f"No scene named {args.scene!r} in the loaded file")
    specs = export_previs(args.output, scene, args.ffprobe, source=args.source, audio=args.audio,
                          updream=args.updream, ffmpeg=args.ffmpeg)
    print("VIDEO " + json.dumps(dict(specs, scene=scene.name, source=args.source)))


if __name__ == "__main__":
    main()
