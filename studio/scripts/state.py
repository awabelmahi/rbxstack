"""Serialize short workspace updates. Never assume a filename establishes ownership."""
import hashlib
import json
import os
import datetime
from pathlib import Path
import shutil
import tempfile

from .sessions import locked, open_pids, focus, launch


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read(ws):
    path = ws.meta / "state.json"
    if path.is_symlink():
        raise ValueError("Unexpected state link")
    if not path.exists():
        return {"project": ws.id}
    data = json.loads(path.read_text(encoding="utf8"))
    if data.get("project") != ws.id:
        raise ValueError("Wrong workspace state")
    return data


def save(ws, data):
    with tempfile.NamedTemporaryFile(dir=ws.meta / "staging", delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(json.dumps(data, indent=2).encode())
    try:
        os.replace(tmp, ws.meta / "state.json")
    finally:
        tmp.unlink(missing_ok=True)


def check_slot(ws, data, mode, suffix):
    target = ws.slot(mode, suffix)
    old = data.get(mode, {})
    if old and old.get("file") != target.name:
        raise ValueError(f"Keep using the original format for {mode}: {old.get('file')}")
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError("Unsafe Studio destination")
    if target.exists() and (not old or digest(target) != old["sha256"]):
        raise ValueError(f"Preserving an untracked or edited file: {target}")
    return target


def prepare(ws, mode, source, exe):
    """Hold the QA run lock separately for the complete lifetime of each test."""
    with locked(ws.meta / "update.lock"):
        data = read(ws)
        target = check_slot(ws, data, mode, source.suffix.lower())
        if source.resolve() == target.resolve():
            raise ValueError("Build outside the Studio workspace")
        with tempfile.NamedTemporaryFile(dir=ws.meta / "staging", delete=False) as handle:
            tmp = Path(handle.name)
        try:
            shutil.copyfile(source, tmp)
            if not tmp.stat().st_size:
                raise ValueError("Empty build")
            sha = digest(tmp)
            same = target.exists() and data[mode]["sha256"] == sha
            pids = open_pids(target)
            if pids:
                if mode == "preview" and same and len(pids) == 1:
                    focus(pids[0])
                    print(f"Reused {target}")
                    return target
                raise RuntimeError(f"Save and close the active {target.name} before replacing it")
            if not same:
                check_slot(ws, data, mode, source.suffix.lower())
                if target.exists():
                    os.replace(tmp, target)
                else:
                    # Exclusive creation even if another application just wrote this path.
                    os.link(tmp, target)
                data[mode] = {"file": target.name, "sha256": sha,
                              "updated": datetime.datetime.now(datetime.timezone.utc).isoformat()}
                save(ws, data)
            if mode == "preview":
                data[mode]["pid"] = launch(exe, target)
                save(ws, data)
            print(f"{target}  sha256={sha}")
            return target
        finally:
            tmp.unlink(missing_ok=True)


def diagnose(ws):
    print("Studio workspace:", ws.root)
    data = read(ws)
    for mode in ("preview", "qa"):
        old = data.get(mode)
        if not old:
            print(mode, "unused")
            continue
        place = check_slot(ws, data, mode, Path(old["file"]).suffix)
        if not place.exists():
            print(mode, "missing file")
        elif os.name == "nt":
            pids = open_pids(place)
            print(mode, "DUPLICATE" if len(pids) > 1 else "open" if pids else "closed", place)
        else:
            print(mode, place)
    if any((ws.meta / "staging").iterdir()):
        print("Staging contains files. Check for an interrupted or running operation.")
