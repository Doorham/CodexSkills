"""Install-time VC++ runtime resolution using only Python stdlib and Windows.

Ship this code and its Microsoft URLs; do not ship Microsoft's EXE/DLL payload.
Existing system runtime is reused in place. Only a missing runtime is downloaded
from Microsoft and extracted privately; no installer, registry or PATH mutation.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

SOURCE_URL = "https://download.visualstudio.microsoft.com/download/pr/ebdab8e5-1d7b-4d9f-a11b-cbb1720c3b12/843068991DAAA1F73AD9F6239BCE4D0F6A07A51F18C37EA2A867E9BECA71295C/VC_redist.x64.exe"
SOURCE_SHA256 = "843068991daaa1f73ad9f6239bce4d0f6a07a51f18c37ea2a867e9beca71295c"
SOURCE_BYTES = 18731856
RUNTIME_VERSION = (14, 51, 36247, 0)
LICENSE_URL = "https://aka.ms/VCRedistLicense"
REQUIRED_DLLS = ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll", "vcomp140.dll")
DLL_HASHES = {
    "msvcp140.dll": "7c26614e1d733892c2deac7e245ce115504b1d80592dd0a01b08e3e5a55f89ca",
    "msvcp140_1.dll": "206c931bf90fdad8816de3b5e2ef80b2bcaa9406c89ecc05fe6fddffe251e982",
    "vcomp140.dll": "95d4ce4a6802d1e18b5e0e1722cc30ea72ca7e033f83828f05c0b7b993fe7cbf",
    "vcruntime140.dll": "d1f4225df2cd877dbf130d5668a021dce3f94118455ff5ec952061c30afc9ce7",
    "vcruntime140_1.dll": "a7146c08f89fe5b04541ab507cdb59ff7b44534d4ba3c668a426c6450a03434e",
}


class VCRuntimeError(RuntimeError):
    pass


class NetworkRequiredError(VCRuntimeError):
    """Install cannot finish offline because no usable local runtime exists."""
    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


def _hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def _system_directory():
    buf = ctypes.create_unicode_buffer(32768)
    if not ctypes.windll.kernel32.GetSystemDirectoryW(buf, len(buf)):
        raise VCRuntimeError("Cannot locate the Windows system directory.")
    return Path(buf.value).resolve()


def _version(path):
    ver = ctypes.WinDLL("version", use_last_error=True)
    dummy = wintypes.DWORD()
    ver.GetFileVersionInfoSizeW.argtypes = (wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD))
    size = ver.GetFileVersionInfoSizeW(str(path), ctypes.byref(dummy))
    if not size:
        return None
    data = ctypes.create_string_buffer(size)
    ver.GetFileVersionInfoW.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p)
    if not ver.GetFileVersionInfoW(str(path), 0, size, data):
        return None
    pointer, length = ctypes.c_void_p(), wintypes.UINT()
    ver.VerQueryValueW.argtypes = (ctypes.c_void_p, wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wintypes.UINT))
    if not ver.VerQueryValueW(data, "\\", ctypes.byref(pointer), ctypes.byref(length)) or length.value < 52:
        return None
    fixed = struct.unpack("<13I", ctypes.string_at(pointer, 52))
    if fixed[0] != 0xFEEF04BD:
        return None
    return (fixed[2] >> 16, fixed[2] & 65535, fixed[3] >> 16, fixed[3] & 65535)


def _x64(path):
    try:
        with Path(path).open("rb") as handle:
            header = handle.read(64)
            if header[:2] != b"MZ":
                return False
            handle.seek(struct.unpack_from("<I", header, 0x3c)[0])
            pe = handle.read(6)
            return pe[:4] == b"PE\0\0" and struct.unpack_from("<H", pe, 4)[0] == 0x8664
    except (OSError, ValueError, struct.error):
        return False


def _command(argv, *, env=None):
    try:
        p = subprocess.run([str(x) for x in argv], capture_output=True, env=env,
                           timeout=60, check=False,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise VCRuntimeError(f"Runtime preparation command failed: {exc}") from exc
    if p.returncode:
        raise VCRuntimeError(p.stderr.decode("utf-8", "replace")[-3000:] or p.stdout.decode("utf-8", "replace")[-3000:])
    return p


def _microsoft_signatures(paths):
    # Paths are passed as data through an environment variable, never interpolated
    # into PowerShell source. No executable from the downloaded package is run.
    env = os.environ.copy()
    env["VIDEO_REVIEW_SIGNATURE_PATHS"] = json.dumps([str(p) for p in paths])
    shell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = """$ErrorActionPreference='Stop'; Import-Module \"$PSHOME\\Modules\\Microsoft.PowerShell.Security\\Microsoft.PowerShell.Security.psd1\"; Import-Module \"$PSHOME\\Modules\\Microsoft.PowerShell.Utility\\Microsoft.PowerShell.Utility.psd1\"; [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); $items=@(); foreach($p in (ConvertFrom-Json $env:VIDEO_REVIEW_SIGNATURE_PATHS)){ $s=Get-AuthenticodeSignature -LiteralPath $p; $items+=@{path=$p;status=[string]$s.Status;subject=[string]$s.SignerCertificate.Subject} }; ConvertTo-Json -InputObject @($items) -Compress"""
    response = _command([shell, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script], env=env)
    try:
        records = json.loads(response.stdout.decode("utf-8-sig"))
    except (ValueError, UnicodeError) as exc:
        raise VCRuntimeError("Could not read Microsoft signature verification results.") from exc
    if not isinstance(records, list) or len(records) != len(paths):
        raise VCRuntimeError("Incomplete Microsoft signature verification results.")
    for record in records:
        if record["status"] != "Valid" or "O=Microsoft Corporation" not in record["subject"]:
            raise VCRuntimeError(f"Microsoft signature validation failed: {record}")
    return records


def _qualified(directory, names, *, allow_newer=False):
    rows = {}
    need_signature = []
    for name in names:
        p = directory / name
        if not p.is_file() or not _x64(p):
            return None
        version = _version(p)
        if version is None or version < RUNTIME_VERSION:
            return None
        sha = _hash(p)
        if sha != DLL_HASHES[name]:
            if not allow_newer:
                return None
            need_signature.append(p)
        rows[name] = {"path": str(p), "version": ".".join(map(str, version)), "sha256": sha, "bytes": p.stat().st_size}
    if need_signature:
        try:
            _microsoft_signatures(need_signature)
        except VCRuntimeError:
            return None
    return rows


def _download(destination):
    partial = destination.with_name(destination.name + ".partial")
    try:
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "VideoReview-Installer/2"})
        with urllib.request.urlopen(request, timeout=45) as response, partial.open("wb") as out:
            if not response.geturl().startswith("https://download.visualstudio.microsoft.com/"):
                raise VCRuntimeError("Microsoft runtime download redirected outside the pinned official host.")
            downloaded = 0
            while True:
                chunk = response.read(1048576)
                if not chunk:
                    break
                downloaded += len(chunk)
                if downloaded > SOURCE_BYTES:
                    raise VCRuntimeError("Microsoft runtime download exceeds the pinned package size.")
                out.write(chunk)
        if downloaded != SOURCE_BYTES or _hash(partial) != SOURCE_SHA256:
            raise VCRuntimeError("Microsoft runtime download failed the pinned SHA256/size check.")
        os.replace(partial, destination)
    except (OSError, urllib.error.URLError) as exc:
        raise VCRuntimeError(f"VC++ runtime is missing and the official download failed: {exc}") from exc
    finally:
        if partial.exists():
            partial.unlink()


def _extract(executable, workspace, names):
    if executable.stat().st_size != SOURCE_BYTES or _hash(executable) != SOURCE_SHA256:
        raise VCRuntimeError("Cached Microsoft package does not match the pinned SHA256/size.")
    signature = _microsoft_signatures([executable])[0]
    content = executable.read_bytes()
    cabinets = []
    cursor = 0
    while True:
        offset = content.find(b"MSCF", cursor)
        if offset < 0:
            break
        cursor = offset + 4
        if offset + 36 > len(content):
            continue
        reserved, size = struct.unpack_from("<II", content, offset + 4)
        if reserved == 0 and 36 < size <= len(content) - offset:
            path = workspace / f"container-{len(cabinets)}.cab"
            path.write_bytes(content[offset:offset+size])
            cabinets.append(path)
    if len(cabinets) != 2:
        raise VCRuntimeError("Unexpected cabinet layout in pinned Microsoft package.")
    expand = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/expand.exe"
    bootstrap, payload, extracted = [workspace / name for name in ("bootstrap", "payload", "dlls")]
    for folder in (bootstrap, payload, extracted):
        folder.mkdir()
    _command([expand, "-F:0", cabinets[0], bootstrap])
    manifest = ET.parse(bootstrap / "0").getroot()
    ns = {"w": "http://schemas.microsoft.com/wix/2008/Burn"}
    selected = next((el.attrib for el in manifest.findall("w:Payload", ns)
                     if el.attrib.get("FilePath", "").lower() == "packages\\vcruntimeminimum_amd64\\cab1.cab"), None)
    if not selected or selected.get("SourcePath") != "a4":
        raise VCRuntimeError("Pinned Microsoft x64 payload is missing.")
    _command([expand, "-F:a4", cabinets[1], payload])
    inner = payload / "a4"
    if hashlib.sha1(inner.read_bytes()).hexdigest() != selected["Hash"].lower():
        raise VCRuntimeError("Microsoft x64 payload differs from signed bundle manifest.")
    _command([expand, "-F:*", inner, extracted])
    result = {}
    for name in names:
        p = extracted / (name + "_amd64")
        if not p.is_file() or _hash(p) != DLL_HASHES[name] or not _x64(p):
            raise VCRuntimeError(f"Extracted Microsoft DLL verification failed: {name}")
        result[name] = p
    return result, signature


def _base_result(names):
    return {"dll_dir": None, "dll_paths": {}, "reused_system": False, "reused_private": False,
            "downloaded": False, "requires_network": False, "requested_dlls": names,
            "source_url": SOURCE_URL, "source_sha256": SOURCE_SHA256,
            "source_bytes": SOURCE_BYTES, "license_url": LICENSE_URL,
            "distribution_contains_microsoft_binaries": False,
            "network_policy": "Only installation on a machine without a usable local VC++ runtime needs the pinned Microsoft download."}


def ensure_vc_runtime(target_dir, dll_names=REQUIRED_DLLS, *, allow_download=True, cache_dir=None, existing_dirs=()):
    """Resolve x64 VC++ runtime; return dll_dir=None when using System32 in place.

    Only install-time calls may download. allow_download=False enforces local-only
    resolution and raises NetworkRequiredError with explicit details when missing.
    cache_dir can contain a previously fetched, pinned vc_redist.x64.exe; do not
    copy that cache or private DLLs into a redistributed package.
    """
    if os.name != "nt" or ctypes.sizeof(ctypes.c_void_p) != 8:
        raise VCRuntimeError("VC++ runtime resolution requires 64-bit Python on Windows.")
    names = list(dict.fromkeys(str(n).lower() for n in dll_names))
    if not names or any(n not in DLL_HASHES for n in names):
        raise VCRuntimeError("Unsupported VC++ DLL name; only the reviewed runtime set is allowed.")
    target = Path(target_dir).expanduser().resolve()
    system = _system_directory()
    windows = Path(os.environ.get("SystemRoot", r"C:\Windows")).resolve()
    if target == windows or windows in target.parents:
        raise VCRuntimeError("The private runtime target must be outside the Windows directory.")
    result = _base_result(names)
    existing = _qualified(system, names, allow_newer=True)
    if existing:
        result.update(reused_system=True, source="system32", dll_paths={n: x["path"] for n, x in existing.items()}, files=existing)
        return result
    for directory in (target, *existing_dirs):
        directory = Path(directory).resolve()
        existing = _qualified(directory, names)
        if existing:
            result.update(reused_private=True, source="existing_private", dll_dir=str(directory),
                          dll_paths={n: x["path"] for n, x in existing.items()}, files=existing)
            return result
    cache = Path(cache_dir).expanduser().resolve() if cache_dir else target.parent / ".vc-cache"
    if cache == windows or windows in cache.parents:
        raise VCRuntimeError("The runtime download cache must be outside the Windows directory.")
    executable = cache / "vc_redist.x64.exe"
    cached = executable.is_file() and executable.stat().st_size == SOURCE_BYTES and _hash(executable) == SOURCE_SHA256
    if not cached and not allow_download:
        result.update(requires_network=True, source="missing")
        raise NetworkRequiredError("VC++ runtime is missing. Installation needs an 18.7 MB download directly from Microsoft; no system installer is run.", result)
    cache.mkdir(parents=True, exist_ok=True)
    if not cached:
        _download(executable)
        result["downloaded"] = True
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vc-extract-", dir=cache) as temp:
        workspace = Path(temp).resolve()
        if workspace.parent != cache.resolve():
            raise VCRuntimeError("Unexpected temporary runtime extraction location.")
        sources, signature = _extract(executable, workspace, names)
        for name, source in sources.items():
            tmp = target / (name + ".installing")
            shutil.copyfile(source, tmp)
            if _hash(tmp) != DLL_HASHES[name]:
                raise VCRuntimeError(f"Private DLL copy verification failed: {name}")
            os.replace(tmp, target / name)
    installed = _qualified(target, names)
    if not installed:
        raise VCRuntimeError("Private Microsoft runtime post-install verification failed.")
    result.update(source="official_download" if result["downloaded"] else "official_local_cache",
                  dll_dir=str(target), dll_paths={n: x["path"] for n, x in installed.items()}, files=installed,
                  source_signature=signature, download_cache=str(executable))
    (target / "vc-runtime-install.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return result
