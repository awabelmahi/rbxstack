"""Private start-place deployment. No retries or credential-bearing redirects."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from urllib import request, parse, error


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(path, body=None):
    headers = {"x-api-key": os.environ["ROBLOX_API_KEY"]}
    if body is not None:
        headers["Content-Type"] = "application/octet-stream"
    req = request.Request("https://apis.roblox.com" + path, data=body, headers=headers)
    client = request.build_opener(NoRedirect)
    try:
        with client.open(req, timeout=90) as response:
            return response.read()
    except error.HTTPError as exc:
        url = exc.headers.get("Location", "")
        if body is not None or exc.code not in (301, 302, 307, 308):
            raise
        parsed = parse.urlsplit(url)
        if parsed.scheme != "https" or not (parsed.hostname or "").endswith(".rbxcdn.com"):
            raise ValueError("Unrecognized delivery host") from None
        with client.open(url, timeout=90) as response:
            return response.read()


def verify_target(universe, place):
    base = f"/cloud/v2/universes/{universe}"
    meta = json.loads(fetch(base))
    target = f"universes/{universe}/places/{place}"
    if meta.get("visibility") != "PRIVATE" or meta.get("path") != f"universes/{universe}":
        raise ValueError("Expected private universe")
    if meta.get("rootPlace") not in (target, f"places/{place}"):
        raise ValueError("Start place mismatch")
    if json.loads(fetch("/cloud/v2/" + target)).get("path") != target:
        raise ValueError("Place mismatch")


def digest(data):
    return sha256(data).hexdigest()


def download(place, version=""):
    data = fetch(f"/asset-delivery-api/v1/assetId/{place}" + version)
    if not data.startswith(b"<roblox"):
        raise ValueError("Expected a Roblox place")
    return data


def deploy(universe, place, directory, candidate=None, expected=None):
    if not all(re.fullmatch("[1-9][0-9]*", x) for x in (universe, place)):
        raise ValueError("Numeric universe and place IDs required")
    verify_target(universe, place)
    backup = directory / f"{universe}-{place}.rbxl"
    current = download(place)
    if candidate is None:
        directory.mkdir(parents=True, exist_ok=True)
        with backup.open("xb") as out:
            out.write(current)
        print("Rollback", backup, digest(current))
        return
    data = candidate.read_bytes()
    if not data.startswith(b"<roblox!") or digest(data) != expected:
        raise ValueError("Reviewed binary hash or format mismatch")
    if current != backup.read_bytes():
        raise ValueError("Remote changed since backup")
    verify_target(universe, place)
    result = json.loads(fetch(f"/universes/v1/{universe}/places/{place}/versions?versionType=Published", data))
    version = result["versionNumber"]
    if type(version) is not int or version < 1:
        raise ValueError("Unknown published version")
    print("Upload accepted, version", version, flush=True)
    verify_target(universe, place)
    remote = download(place, f"/version/{version}")
    print("Downloaded SHA-256", digest(remote))
    if remote != data:
        raise ValueError("Upload accepted but downloaded bytes differ. Inspect before any retry")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["backup", "publish"])
    cli.add_argument("directory", type=Path)
    cli.add_argument("--artifact", type=Path)
    cli.add_argument("--sha256")
    args = cli.parse_args()
    if args.mode == "publish" and not (args.artifact and args.sha256):
        cli.error("publish requires --artifact and --sha256")
    try:
        deploy(os.environ["ROBLOX_UNIVERSE_ID"], os.environ["ROBLOX_PLACE_ID"],
               args.directory, args.artifact if args.mode == "publish" else None, args.sha256)
    except error.HTTPError as exc:
        sys.exit(f"HTTP {exc.code}. Check target state before retrying.")
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Deployment stopped ({type(exc).__name__}). Check configuration, backup and remote state before retrying.")
