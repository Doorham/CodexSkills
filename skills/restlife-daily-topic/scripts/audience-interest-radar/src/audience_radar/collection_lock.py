from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Protocol


class CollectionLockBusyError(RuntimeError):
    """Raised when another process already owns the collection lock."""


class _AcquiredLock(Protocol):
    def release(self) -> None: ...

    def __enter__(self) -> "_AcquiredLock": ...

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None: ...


def _lock_identity(state_file: str | Path) -> str:
    normalized = str(Path(state_file).resolve(strict=False)).casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    _ERROR_ALREADY_EXISTS = 183
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    _kernel32.CreateMutexW.restype = wintypes.HANDLE
    _kernel32.ReleaseMutex.argtypes = [wintypes.HANDLE]
    _kernel32.ReleaseMutex.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL


    class _WindowsMutex:
        def __init__(self, handle: int) -> None:
            self._handle = handle

        def release(self) -> None:
            handle = self._handle
            if handle is None:
                return
            self._handle = None
            try:
                if not _kernel32.ReleaseMutex(handle):
                    error = ctypes.get_last_error()
                    raise OSError(error, "无法释放观众雷达采集互斥锁")
            finally:
                _kernel32.CloseHandle(handle)

        def __enter__(self) -> "_WindowsMutex":
            return self

        def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
            self.release()


    def acquire_collection_lock(state_file: str | Path) -> _AcquiredLock:
        name = f"Local\\RestLifeAudienceRadar-{_lock_identity(state_file)}"
        ctypes.set_last_error(0)
        handle = _kernel32.CreateMutexW(None, True, name)
        if not handle:
            error = ctypes.get_last_error()
            raise OSError(error, "无法创建观众雷达采集互斥锁")
        error = ctypes.get_last_error()
        if error == _ERROR_ALREADY_EXISTS:
            _kernel32.CloseHandle(handle)
            raise CollectionLockBusyError("另一采集进程正在运行")
        return _WindowsMutex(handle)


else:
    import fcntl


    class _PosixFileLock:
        def __init__(self, descriptor: int) -> None:
            self._descriptor = descriptor

        def release(self) -> None:
            descriptor = self._descriptor
            if descriptor is None:
                return
            self._descriptor = None
            try:
                fcntl.flock(descriptor, fcntl.LOCK_UN)
            finally:
                os.close(descriptor)

        def __enter__(self) -> "_PosixFileLock":
            return self

        def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
            self.release()


    def acquire_collection_lock(state_file: str | Path) -> _AcquiredLock:
        target = Path(state_file)
        target.parent.mkdir(parents=True, exist_ok=True)
        lock_path = target.with_name(f".{target.name}.collection.lock")
        descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            os.close(descriptor)
            raise CollectionLockBusyError("另一采集进程正在运行") from exc
        except Exception:
            os.close(descriptor)
            raise
        return _PosixFileLock(descriptor)
