"""Protect a single Studio slot. Never terminate an interactive editor."""
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess


@contextmanager
def locked(path: Path):
    """Hold a separate persistent lock file during inspection, staging and launch."""
    if path.is_symlink():
        raise RuntimeError("Refusing a redirected Studio lock")
    with path.open("a+b") as stream:
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError(f"Studio slot busy or inaccessible: {path}") from exc
        # Closing the descriptor releases the lock, including on an abnormal exit.
        yield


def _psutil():
    try:
        import psutil
    except ImportError:
        raise RuntimeError("Studio session checks require python -m pip install psutil") from None
    return psutil


def _windows(pid):
    import win32gui
    import win32process
    handles = []

    def collect(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32process.GetWindowThreadProcessId(hwnd)[1] == pid:
            handles.append((hwnd, win32gui.GetWindowText(hwnd)))
        return True

    win32gui.EnumWindows(collect, None)
    return handles


def _matches(proc, target):
    args = proc.cmdline()
    if not args:
        raise RuntimeError("Cannot identify a running Studio session")
    for arg in args[1:]:
        value = arg.split("=", 1)[1] if arg.startswith("-") and "=" in arg else arg
        value = value.strip('"')
        if not value.lower().endswith((".rbxl", ".rbxlx")):
            continue
        path = Path(value)
        if not path.is_absolute():
            path = Path(proc.cwd()) / path
        if path.resolve() == target:
            return True
    return False


# PID alone is insufficient for focus. Keep only processes verified in this invocation.
_verified = {}


def open_pids(place: Path) -> list[int]:
    """Find exact Studio command lines. Treat ambiguous open files as busy."""
    psutil = _psutil()
    target = place.resolve()
    matched = []
    for proc in psutil.process_iter(["name"]):
        if (proc.info["name"] or "").casefold() != "robloxstudiobeta.exe":
            continue
        try:
            if _matches(proc, target):
                if proc.is_running():
                    matched.append(proc.pid)
                    _verified[proc.pid] = proc, target
                continue
            # A user can open the slot from Recents in a previously launched Studio.
            if os.name == "nt" and any(target.stem.casefold() in title.casefold()
                                       for _, title in _windows(proc.pid)):
                raise RuntimeError(f"Studio may already be editing {target.name}")
        except psutil.NoSuchProcess:
            continue
        except psutil.AccessDenied as exc:
            raise RuntimeError(f"Cannot inspect Studio process {proc.pid}") from exc
    if not matched:
        for lock in (Path(str(target) + ".lock"), target.with_suffix(".lock")):
            try:
                lock.lstat()
            except FileNotFoundError:
                continue
            raise RuntimeError(f"Studio lock present: {lock}. Verify the place is closed.")
    return matched


def focus(pid: int):
    """Best effort. Startup or Windows focus policy can prevent activation."""
    import win32con
    import win32gui
    import win32process
    import pywintypes

    proc, target = _verified[pid]
    if not proc.is_running() or not _matches(proc, target):
        raise RuntimeError("The matching Studio session changed. Retry preview.")
    for hwnd, title in _windows(pid):
        if not title or win32process.GetWindowThreadProcessId(hwnd)[1] != pid:
            continue
        try:
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
            return
        except pywintypes.error:
            break
    print(f"Studio {pid} is already running. Select its window when ready.")


def launch(exe: Path, place: Path) -> int:
    """Caller holds the slot lock until Popen has created the preview process."""
    return subprocess.Popen([str(exe), str(place.resolve(strict=True))]).pid
