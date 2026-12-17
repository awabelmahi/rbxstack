"""Join same-sized stills, before on the left. Never overwrite an existing file."""
import argparse
import json
from pathlib import Path
import subprocess


def dimensions(image):
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "json", str(image.resolve(strict=True))])
    stream = json.loads(data)["streams"][0]
    return stream["width"], stream["height"]


def compare(before, after, output):
    if output.suffix.lower() != ".png":
        raise ValueError("Provide a .png destination")
    if dimensions(before) != dimensions(after):
        raise ValueError("Viewport dimensions differ. Recapture at the same size.")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n",
                    "-i", str(before.resolve()), "-i", str(after.resolve()),
                    "-filter_complex", "[0:v]format=rgba[a];[1:v]format=rgba[b];[a][b]hstack",
                    "-frames:v", "1", "-update", "1", str(output.resolve())], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
