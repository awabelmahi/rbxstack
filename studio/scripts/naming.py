"""Stable Windows-compatible game and place names."""
import re
import unicodedata


def sanitize(name: str) -> str:
    if not isinstance(name, str):
        raise ValueError("Project name must be a string")
    name = unicodedata.normalize("NFC", name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', " ", name)
    name = " ".join(name.split()).strip(" .")
    # Bound component length even on filesystems with byte-based limits.
    name = name.encode("utf-8")[:96].decode("utf-8", "ignore").rstrip(" .")
    if not name:
        raise ValueError("Choose a readable project name")
    stem = name.partition(".")[0].rstrip()
    if re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³]", stem, re.I):
        name = "_" + name
    return name


def place_name(name: str, mode: str, suffix: str) -> str:
    labels = {"preview": "Playtest", "qa": "QA"}
    if mode not in labels or suffix not in (".rbxl", ".rbxlx"):
        raise ValueError("Expected preview or qa and a Roblox place extension")
    return f"{sanitize(name)} - {labels[mode]}{suffix}"
