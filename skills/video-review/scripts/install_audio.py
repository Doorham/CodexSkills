"""Install verified, private, CPU audio dependencies from a local distribution.

Called by the conversation's installer, not by review_video. No pip or global
installation is used. Existing base and Microsoft runtimes are reused when suitable.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
EXPANDED_ASSETS = []


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_child(root, relative):
    root = Path(root).resolve()
    child = (root / relative).resolve()
    if child == root or root not in child.parents:
        raise ValueError("Archive path escapes its intended directory.")
    return child


def extract(archive, destination, select=None):
    with zipfile.ZipFile(archive) as source:
        for info in source.infolist():
            if info.is_dir() or (select and not select(info.filename)):
                continue
            target = safe_child(destination, info.filename)
            target.parent.mkdir(parents=True, exist_ok=True)
            with source.open(info) as incoming, target.open("wb") as outgoing:
                shutil.copyfileobj(incoming, outgoing)
    EXPANDED_ASSETS.append(Path(archive).name)


def verified(dependencies, entry):
    path = safe_child(dependencies, entry["archive"])
    if not path.is_file() or sha(path) != entry["sha256"]:
        raise ValueError("Missing or altered audio distribution asset: " + str(path))
    return path


def copy_asset(dependencies, entry, target, previous=None):
    for candidate in (previous, target):
        if candidate and Path(candidate).is_file() and sha(candidate) == entry["sha256"]:
            return str(Path(candidate).resolve())
    source = verified(dependencies, entry)
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    EXPANDED_ASSETS.append(Path(source).name)
    return str(Path(target).resolve())


def install(args):
    distribution = Path(args.distribution).resolve(strict=True)
    dependencies = distribution / "dependencies"
    manifest = json.loads((dependencies / "audio" / "manifest.json").read_text(encoding="utf-8"))
    base_path = Path(args.base_config).resolve(strict=True)
    base = json.loads(base_path.read_text(encoding="utf-8-sig"))
    runtime = Path(args.runtime_root).resolve() if args.runtime_root else base_path.parent
    target = runtime / "audio"
    config_path = base_path.with_name("audio-config.json")
    previous_path = Path(args.previous_audio_config) if args.previous_audio_config else config_path
    try:
        old = json.loads(previous_path.read_text(encoding="utf-8-sig"))
        if not isinstance(old, dict):
            old = {}
    except (OSError, ValueError):
        old = {}
    old_speech = old.get("speech") or {}
    old_vc = old.get("vc_runtime") or {}
    vc_root = target / "vc-runtime"
    # No separately collected VC redistributable installer/DLL is shipped.
    # Reuse working Windows libraries; missing runtimes come from Microsoft and
    # extracted privately. No system installer or administrator rights are used.
    from vc_runtime import ensure_vc_runtime
    vc = ensure_vc_runtime(vc_root, ["msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll", "vcomp140.dll"],
                           existing_dirs=[old_vc["dll_dir"]] if old_vc.get("dll_dir") else [],
                           cache_dir=Path(old_vc["download_cache"]).parent if old_vc.get("download_cache") else None)
    runtime_entry = manifest["speech"]["runtime"]
    expected_files = dict(runtime_entry["files"])
    if vc.get("dll_dir"):
        expected_files.update({name: item["sha256"] for name, item in vc["files"].items()})
    previous_exe = old_speech.get("executable")
    previous_root = Path(previous_exe).resolve().parent if previous_exe else None
    if previous_root and str(previous_root).isascii() and all(
            (previous_root / name).is_file() and sha(previous_root / name) == digest
            for name, digest in expected_files.items()):
        whisper_root = previous_root
    else:
        whisper_root = target / "whisper"
        extract(verified(dependencies, runtime_entry), whisper_root)
        if vc.get("dll_dir"):
            for name, path in vc["dll_paths"].items():
                shutil.copyfile(path, whisper_root / name)
    executable = whisper_root / "whisper-cli.exe"
    checked = subprocess.run([str(executable), "-h"], capture_output=True, timeout=15)
    if checked.returncode != 0:
        raise RuntimeError("The private speech runtime failed to start.")
    speech_model = copy_asset(dependencies, manifest["speech"]["model"], target / "models" / "ggml-small-q5_1.bin", old_speech.get("model"))
    vad_model = copy_asset(dependencies, manifest["speech"]["vad"], target / "models" / "ggml-silero-v6.2.0.bin", old_speech.get("vad_model"))
    for entry in manifest["licenses"]:
        name = Path(entry["archive"]).name
        previous_license = previous_root.parent / "licenses" / name if previous_root else None
        copy_asset(dependencies, entry, target / "licenses" / name, previous_license)
    config = {"schema_version": 1,
              "speech": {"executable": str(executable), "model": speech_model, "vad_model": vad_model,
                         "threads": min(8, max(1, (os.cpu_count() or 8) // 2)), "model_sha256": manifest["speech"]["model"]["sha256"]},
              "vc_runtime": vc}
    speech_smoke(base_path.parent, config)
    commit_config(config_path, base_path, base, config)
    print(json.dumps({"status": "ok", "audio_config": str(config_path),
                      "vc_runtime": vc, "expanded_assets": EXPANDED_ASSETS,
                      "private_audio_bytes": sum(p.stat().st_size for p in target.rglob("*") if p.is_file())}))
    return 0


def commit_config(config_path, base_path, base, config):
    pending = config_path.with_suffix(".pending.json")
    pending.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(pending, config_path)
    base["audio_config"] = str(config_path)
    base_path.write_text(json.dumps(base, ensure_ascii=False, indent=2), encoding="utf-8")


def speech_smoke(runtime, config):
    import wave
    from speech_whisper import transcribe
    directory = runtime / "install-check" / "speech"
    directory.mkdir(parents=True, exist_ok=True)
    fixture = directory / "silence.wav"
    with wave.open(str(fixture), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(bytes(32000))
    values = config["speech"]
    result = transcribe(fixture, values["executable"], values["model"],
                        output_dir=directory, vad_model=values["vad_model"],
                        threads=values["threads"], timeout=30, language="zh")
    if result["status"] != "no_transcript":
        raise RuntimeError("Speech runtime smoke test invented text for digital silence.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--distribution")
    parser.add_argument("--base-config")
    parser.add_argument("--runtime-root")
    parser.add_argument("--previous-audio-config")
    args = parser.parse_args()
    return install(args)


if __name__ == "__main__":
    try:
        # Embedded Python does not add the script directory to sys.path.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        sys.stdout.reconfigure(encoding="utf-8")
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False))
        raise SystemExit(1)
