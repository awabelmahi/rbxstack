"""Run a local place copy in Windows Studio. Use trusted places and fixtures only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
import uuid

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from studio.scripts import cleanup, state, workspace
from studio.scripts.sessions import locked


def driver(source, clients=1, capture=False):
    if "]====]" in source or clients not in range(1, 9):
        raise ValueError("Unsupported scenario delimiter or player count")
    play = 'ExecutePlayModeAsync("qa")' if clients == 1 else f'ExecuteMultiplayerTestAsync({clients}, "qa")'
    screenshot = """
local shot = Instance.new("LocalScript")
shot.Source = [====[
if not game:IsLoaded() then game.Loaded:Wait() end
task.wait(5)
game:GetService("CaptureService"):CaptureScreenshot(function() end)
]====]
shot.Parent = game:GetService("StarterPlayer").StarterPlayerScripts
""" if capture else ""
    return f"""
local tests = game:GetService("StudioTestService")
assert(tests.EditModeActive and game.PlaceId == 0 and game.GameId == 0, "Local copy required")
{screenshot}
local fixture = Instance.new("Script")
fixture.Source = [====[
local function scenario()
{source}
end
local success, message = pcall(scenario)
game:GetService("StudioTestService"):EndTest(if success then "PASS" else "FAIL " .. tostring(message))
]====]
fixture.Parent = game:GetService("ServerScriptService")
-- Let the local DataModel finish initializing before entering Play mode.
task.wait(4)
local result = tests:{play}
print("RBXSTACK " .. tostring(result))
"""


def passed(log, code):
    return code == 0 and [line for line in log.splitlines() if line.startswith("RBXSTACK ")] == ["RBXSTACK PASS"]


def frames(cache, pid, start, dest):
    for path in cache.glob(f"wob-{pid}*"):
        if not re.fullmatch(fr"wob-{pid}\d{{6}}", path.name):
            continue
        try:
            if path.stat().st_mtime < start:
                continue
            data = path.read_bytes()
            if data.startswith(b"\x89PNG") and data.endswith(b"IEND\xaeB`\x82"):
                (dest / (path.name[-6:] + ".png")).write_bytes(data)
        except (PermissionError, FileNotFoundError):
            continue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("qa", "preview"))
    parser.add_argument("place", type=Path)
    parser.add_argument("--scenario", type=Path, help="Server Luau body. Assert on failure.")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--clients", type=int, choices=range(1, 9), default=1)
    parser.add_argument("--capture", action="store_true", help="Require a single-player PNG")
    args = parser.parse_args()
    if args.timeout <= 0 or args.place.suffix.lower() not in (".rbxl", ".rbxlx"):
        parser.error("Expected a positive timeout and .rbxl or .rbxlx")
    if args.mode == "preview" and (args.capture or args.scenario or args.clients != 1):
        parser.error("Scenarios and captures require qa")
    if args.capture and args.clients != 1:
        parser.error("Capture is only supported for a single Studio client")
    local = Path(os.environ["LOCALAPPDATA"]) / "Roblox"
    exe = max((local / "Versions").glob("*/RobloxStudioBeta.exe"),
              key=lambda p: p.stat().st_mtime, default=None)
    if not exe:
        parser.error("Install Roblox Studio for this Windows account")
    ws = workspace.load(Path.cwd())
    if args.mode == "preview":
        state.prepare(ws, "preview", args.place, exe)
        return
    with locked(ws.meta / "qa.lock"):
        place = state.prepare(ws, "qa", args.place, exe)
        run_id = uuid.uuid4().hex
        dest = ws.meta / "reports" / run_id
        dest.mkdir()
        print(dest, flush=True)
        log = ws.meta / "logs" / (run_id + ".log")
        captures = ws.meta / "captures" / run_id
        if args.capture:
            captures.mkdir()
        try:
            qa(args, local, exe, place, dest, log, captures)
        except Exception as exc:
            (dest / "error.txt").write_text(str(exc), encoding="utf8")
            cleanup.record(ws, run_id, False)
            raise
        cleanup.record(ws, run_id, True)
        print("Studio QA passed and cleanup verified")


def qa(args, local, exe, place, dest, log, captures):
    from studio.scripts.lifetime import session
    import win32event
    import win32process
    scenario = args.scenario.read_text(encoding="utf-8-sig") if args.scenario else """
assert(game:GetService("RunService"):IsRunning())
local players = game:GetService("Players")
local player = players:GetPlayers()[1] or players.PlayerAdded:Wait()
assert(player.Character or player.CharacterAdded:Wait())
task.wait(10)
"""
    script = dest / "run.luau"
    script.write_text(driver(scenario, args.clients, args.capture), encoding="utf-8")
    argv = [str(exe), "--task", "RunScript", "--localPlaceFile", str(place),
            "--runScriptFile", str(script), "--outputFile", str(log), "--quitAfterExecution"]
    start = time.time()
    deadline = time.monotonic() + args.timeout
    with session(argv) as (proc, pid):
        while True:
            exited = win32event.WaitForSingleObject(proc, 200) == 0
            if args.capture:
                frames(local / "tmp-capture-storage", pid, start, captures)
            if exited:
                break
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timed out after {args.timeout}s. Inspect {dest}")
        code = win32process.GetExitCodeProcess(proc)
    ok = passed(log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else "", code)
    result = {"studio": exe.parent.name, "pid": pid, "clients": args.clients, "exit": code,
              "passed": ok and (not args.capture or any(captures.glob("*.png"))),
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (place, script)}}
    (dest / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not result["passed"]:
        raise RuntimeError(f"Missing evidence or failed test. Inspect {dest}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
