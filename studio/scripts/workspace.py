"""A stable local workspace shared by checkouts of the same configured game."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import stat
from uuid import UUID, uuid4

if __package__:
    from .naming import place_name, sanitize
else:  # Direct invocation of studio/scripts/run.py
    from naming import place_name, sanitize


def reject_link(path: Path) -> None:
    try:
        attrs = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(attrs.st_mode) or getattr(attrs, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing redirected workspace path: {path}")


@dataclass(frozen=True)
class Workspace:
    root: Path
    id: str
    name: str
    keep: int

    @property
    def meta(self) -> Path:
        return self.root / ".rbxstack"

    def slot(self, mode: str, suffix: str) -> Path:
        path = self.root / place_name(self.name, mode, suffix)
        reject_link(self.root)
        reject_link(path)
        return path


def _root(project: Path, name: str) -> Path:
    parent = Path(os.environ.get("RBXSTACK_ROOT", Path.home() / "Roblox")).expanduser()
    if not parent.is_absolute():
        raise ValueError("RBXSTACK_ROOT must be an absolute directory")
    root = parent.resolve() / name
    reject_link(root)
    if root.is_relative_to(project) or project.is_relative_to(root):
        raise ValueError("Set RBXSTACK_ROOT outside the game checkout")
    return root


def _prepare(ws: Workspace) -> Workspace:
    marker = ws.meta / "project.id"
    try:
        ws.root.mkdir(parents=True)
    except FileExistsError:
        reject_link(ws.root)
        reject_link(ws.meta)
        reject_link(marker)
        if not marker.is_file() or marker.read_text(encoding="ascii").strip() != ws.id:
            raise ValueError(f"Workspace already in use or unrecognized: {ws.root}. Choose a distinct name.")
    else:
        ws.meta.mkdir()
        with marker.open("x", encoding="ascii") as out:
            out.write(ws.id + "\n")
    for label in ("staging", "backups", "logs", "captures", "reports"):
        folder = ws.meta / label
        reject_link(folder)
        folder.mkdir(exist_ok=True)
    return ws


def init_project(project: Path, name: str | None = None) -> Workspace:
    project = project.resolve(strict=True)
    config = project / "rbxstack.toml"
    if config.exists() or config.is_symlink():
        raise FileExistsError(f"{config} already exists. Load the existing project instead.")
    if name is None:
        source = project / "default.project.json"
        name = project.name
        if source.is_file():
            name = json.loads(source.read_text(encoding="utf-8-sig")).get("name") or name
    clean = sanitize(name)
    root = _root(project, clean)
    if root.exists():
        raise ValueError(f"Workspace already exists: {root}. Choose a distinct project name.")
    ws = Workspace(root, str(uuid4()), clean, 10)
    with config.open("x", encoding="utf-8", newline="\n") as out:
        out.write(f'[project]\nid = "{ws.id}"\nname = {json.dumps(clean, ensure_ascii=False)}\n'
                  f'\n[cleanup]\nkeep_successful_logs = {ws.keep}\n')
    return _prepare(ws)


def load(project: Path) -> Workspace:
    try:
        import tomllib
    except ModuleNotFoundError:
        try:
            import tomli as tomllib
        except ModuleNotFoundError:
            raise ValueError("Python 3.10 requires tomli. Run python -m pip install tomli") from None
    project = project.resolve(strict=True)
    config = project / "rbxstack.toml"
    reject_link(config)
    with config.open("rb") as source:
        data = tomllib.load(source)
    try:
        name = sanitize(data["project"]["name"])
        identity = str(UUID(data["project"]["id"]))
        keep = data.get("cleanup", {}).get("keep_successful_logs", 10)
    except (KeyError, AttributeError, TypeError) as exc:
        raise ValueError("Expected project.name, project.id (UUID) and optional cleanup table") from exc
    if type(keep) is not int or keep < 0:
        raise ValueError("cleanup.keep_successful_logs must be a nonnegative integer")
    return _prepare(Workspace(_root(project, name), identity, name, keep))
