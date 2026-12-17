"""Build a portable local Vercel before/after evidence bundle from two PNGs."""
import argparse
from pathlib import Path
import shutil
import struct
import subprocess
from urllib.parse import urlsplit

PACKAGE = "@vercel/before-and-after@0.0.4"
NAMES = ("before.png", "after.png")


def size(image):
    with image.open("rb") as file:
        header = file.read(24)
    if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"):
        raise ValueError(f"Expected a PNG capture: {image}")
    return struct.unpack(">II", header[16:])


def markdown(out, links):
    # CLI image mode prints a relative table. Never give it URLs or missing files,
    # which would enter its browser capture and automatic upload mode.
    npx = shutil.which("npx.cmd") or shutil.which("npx")
    if not npx:
        raise RuntimeError("Install Node.js for Vercel, or use --offline with FFmpeg")
    table = subprocess.check_output(
        [npx, "--yes", PACKAGE, *NAMES, "--markdown"], cwd=out, text=True, encoding="utf8"
    )
    if not all(f"]({name})" in table for name in NAMES):
        raise RuntimeError("Unexpected Vercel table. Inspect the local captures.")
    if links:
        for name, url in zip(NAMES, links):
            parsed = urlsplit(url)
            if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                    or any(c in url for c in " ()|<>\\\n\r\t")):
                raise ValueError("Provide two already approved, Markdown-safe HTTPS image links")
            table = table.replace(f"]({name})", f"]({url})")
    (out / "comparison.md").write_text(table, encoding="utf8")


def pair(before, after, out, *, links=None, offline=False, side_by_side=False):
    if offline and links:
        raise ValueError("--links requires Vercel Markdown")
    if size(before) != size(after):
        raise ValueError("Recapture both views at the same resolution.")
    out.mkdir(parents=True, exist_ok=False)
    for source, name in zip((before, after), NAMES):
        shutil.copyfile(source, out / name)
    if not offline:
        markdown(out, links)
    if offline or side_by_side:
        from compare import compare
        compare(out / NAMES[0], out / NAMES[1], out / "comparison.png")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("output", type=Path, help="New local evidence directory")
    cli.add_argument("--links", nargs=2, metavar=("BEFORE_URL", "AFTER_URL"),
                     help="Substitute approved image links into Markdown without uploading")
    cli.add_argument("--side-by-side", action="store_true", help="Also output comparison.png via FFmpeg")
    cli.add_argument("--offline", action="store_true", help="Only use FFmpeg, skip npm and Markdown")
    args = cli.parse_args()
    try:
        pair(args.before, args.after, args.output, links=args.links,
             offline=args.offline, side_by_side=args.side_by_side)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        cli.error(str(error))
    print(args.output.resolve())
