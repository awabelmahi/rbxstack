"""Run from the game directory with Python 3.10+ and Rokit tools installed."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def check_assets():
    root = (ROOT / "assets").resolve()
    records = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("assets/manifest.json must be an array")
    seen = set()
    for item in records:
        path = (root / item["path"]).resolve()
        if not path.is_relative_to(root) or not path.is_file() or path in seen:
            raise ValueError(f"Missing, duplicate or external asset {path}")
        if not path.stat().st_size or path.suffix.lower() not in {
            ".png", ".jpg", ".jpeg", ".fbx", ".obj", ".glb", ".mp3", ".wav", ".ogg", ".rbxm"
        }:
            raise ValueError(f"Empty or unsupported asset {path}")
        if not item["source"].strip() or not item["license"].strip():
            raise ValueError(f"Missing asset provenance {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Asset digest changed {path}")
        seen.add(path)
    print(f"Verified {len(seen)} manifest entries", flush=True)


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets-only", action="store_true")
    args = parser.parse_args()
    check_assets()
    if not args.assets_only:
        run("stylua", "--check", "src", "tests")
        run("selene", "src", "tests")
        run("luau-lsp", "analyze", "--platform=standard", "src/shared", "tests")
        tests = sorted((ROOT / "tests").glob("*.luau"))
        if not tests:
            raise SystemExit("No test entry points")
        for test in tests:
            run("lune", "run", test.relative_to(ROOT).as_posix())
        build = ROOT / "build"
        build.mkdir(exist_ok=True)
        run("rojo", "build", "default.project.json", "-o", "build/game.rbxl")
        digest = hashlib.sha256((build / "game.rbxl").read_bytes()).hexdigest()
        (build / "SHA256SUMS").write_text(f"{digest}  game.rbxl\n", encoding="ascii", newline="\n")
        print(f"Built game.rbxl  {digest}")
