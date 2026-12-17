"""Run a local place copy in Windows Studio. Use trusted places and fixtures only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time



def driver(source, clients=1, capture=False):
    if "]====]" in source or clients not in range(1, 9):
        raise ValueError("Unsupported scenario delimiter or player count")
    play = 'ExecutePlayModeAsync("qa")' if clients == 1 else f'ExecuteMultiplayerTestAsync({clients}, "qa")'
    screenshot = """
local shot = Instance.new("LocalScript")
shot.Source = [====[
task.wait(2)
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
    parser.add_argument("--out", type=Path, default=Path("build/studio"))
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
    args.out.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=args.out)).resolve()
    place = dest / ("Preview" + args.place.suffix)
    shutil.copyfile(args.place, place)
    print(dest, flush=True)
    if args.mode == "preview":
        subprocess.Popen([str(exe), str(place)])
        return
    from lifetime import session
    import win32event
    import win32process
    scenario = args.scenario.read_text(encoding="utf-8-sig") if args.scenario else """
assert(game:GetService("RunService"):IsRunning())
local players = game:GetService("Players")
local player = players:GetPlayers()[1] or players.PlayerAdded:Wait()
assert(player.Character or player.CharacterAdded:Wait())
task.wait(6)
"""
    script, log = dest / "run.luau", dest / "studio.log"
    script.write_text(driver(scenario, args.clients, args.capture), encoding="utf-8")
    argv = [str(exe), "--task", "RunScript", "--localPlaceFile", str(place),
            "--runScriptFile", str(script), "--outputFile", str(log), "--quitAfterExecution"]
    start = time.time()
    deadline = time.monotonic() + args.timeout
    with session(argv) as (proc, pid):
        while True:
            exited = win32event.WaitForSingleObject(proc, 200) == 0
            if args.capture:
                frames(local / "tmp-capture-storage", pid, start, dest)
            if exited:
                break
            if time.monotonic() >= deadline:
                raise TimeoutError(f"Timed out after {args.timeout}s. Inspect {dest}")
        code = win32process.GetExitCodeProcess(proc)
    ok = passed(log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else "", code)
    result = {"studio": exe.parent.name, "pid": pid, "clients": args.clients, "exit": code,
              "passed": ok and (not args.capture or any(dest.glob("*.png"))),
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (place, script)}}
    (dest / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not result["passed"]:
        raise SystemExit(f"Missing evidence or failed test. Inspect {dest}")
    print("Studio QA passed and cleanup verified")


if __name__ == "__main__":
    main()
