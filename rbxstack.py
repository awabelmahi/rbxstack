"""Portable bootstrap and review checks. Python 3.10+."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def skills():
    return {p.parent.name: p.parent for p in sorted(ROOT.glob("*/SKILL.md"))}


def scaffold(path, name=None):
    path = path.resolve()
    if path.is_relative_to(ROOT):
        raise ValueError("Choose a destination outside the toolkit")
    if path.exists():
        raise ValueError("Choose a new directory to avoid overwriting files")
    template = ROOT / "templates/project"
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".env", "build", "Packages")
    shutil.copytree(template, path, ignore=ignore)
    config = path / "default.project.json"
    data = json.loads(config.read_text(encoding="utf-8"))
    data["name"] = name or path.name
    config.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Created {path}. Run rokit install and python scripts/check.py there.")


def install(path, names):
    available = skills()
    chosen = names or list(available)
    if len(set(chosen)) != len(chosen):
        raise ValueError("Duplicate skill")
    for name in chosen:
        if name not in available or (path / name).exists():
            raise ValueError(f"Unknown skill or existing destination: {name}")
    for name in chosen:
        shutil.copytree(available[name], path / name)
    print(f"Installed {len(chosen)} skills. Keep the toolkit checkout for tools and templates.")


def doctor():
    for group, commands in [
        ("Build", "git rokit rojo stylua selene lune luau-lsp"),
        ("Optional", "gh wally blender ffmpeg RobloxStudioBeta"),
    ]:
        for command in commands.split():
            print(f"{group:8} {command:18} {shutil.which(command) or 'not on PATH'}")
    print("PATH inventory only. Run from the game folder after rokit install.")


def check_review(record, sha, author):
    def present(value):
        return isinstance(value, str) and bool(value.strip())

    if not re.fullmatch("[a-f0-9]{40}", sha) or record.get("revision") != sha:
        raise ValueError("Review must match the full candidate SHA")
    reviewer = record.get("reviewer")
    if not present(author) or not present(reviewer) or reviewer.strip().casefold() == author.strip().casefold():
        raise ValueError("Independent reviewer required")
    if record.get("decision") != "approved" or record.get("blockers") != []:
        raise ValueError("Approval without outstanding blockers required")
    checks = record.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError("Missing acceptance evidence")
    for check in checks:
        if not isinstance(check, dict) or not present(check.get("criterion")) or not present(check.get("evidence")) or check.get("result") != "pass":
            raise ValueError("Each required check needs passing evidence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    new = sub.add_parser("new")
    new.add_argument("path", type=Path)
    new.add_argument("--name")
    add = sub.add_parser("install")
    add.add_argument("path", type=Path, help="agent skill directory")
    add.add_argument("skills", nargs="*")
    sub.add_parser("doctor")
    sub.add_parser("list")
    review = sub.add_parser("review")
    review.add_argument("record", type=Path)
    review.add_argument("--author", required=True, help="implementing agent identity")
    args = parser.parse_args()
    if args.action == "new":
        scaffold(args.path, args.name)
    elif args.action == "install":
        install(args.path, args.skills)
    elif args.action == "doctor":
        doctor()
    elif args.action == "list":
        print("\n".join(skills()))
    else:
        git = lambda *cmd: subprocess.check_output(["git", *cmd], text=True).strip()
        if git("status", "--porcelain"):
            raise ValueError("Review requires a clean candidate checkout")
        check_review(json.loads(args.record.read_text(encoding="utf-8")), git("rev-parse", "HEAD"), args.author)
        print("Record matches HEAD. Verify reviewer identity and evidence in the review thread.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
