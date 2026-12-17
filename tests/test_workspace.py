import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from studio.scripts.workspace import init_project, load


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.game = self.base / "Game"
        self.game.mkdir()
        self.root = self.base / "Studio"
        self.config = self.game / "rbxstack.toml"
        env = patch.dict(os.environ, RBXSTACK_ROOT=str(self.root))
        env.start()
        self.addCleanup(env.stop)

    def test_worktree_reuse(self):
        (self.game / "default.project.json").write_text('{"name":"Beacon World"}')
        first = init_project(self.game)
        other = self.base / "other"
        other.mkdir()
        shutil.copy(self.config, other)
        self.assertEqual(load(other), first)
        self.assertEqual(first.root, self.root / "Beacon World")
        self.assertEqual(first.keep, 10)
        for folder in ("staging", "backups", "logs", "captures", "reports"):
            self.assertTrue((first.meta / folder).is_dir())
        for mode, label, runs in [("preview", "Playtest", 50), ("qa", "QA", 20)]:
            paths = {load(other if i % 2 else self.game).slot(mode, ".rbxl") for i in range(runs)}
            self.assertEqual(paths, {first.root / f"Beacon World - {label}.rbxl"})

    def test_exclusive_init_and_other_game(self):
        first = init_project(self.game)
        before = self.config.read_bytes()
        with self.assertRaises(FileExistsError):
            init_project(self.game, "Rename")
        self.assertEqual(self.config.read_bytes(), before)
        other = self.base / "second"
        other.mkdir()
        with self.assertRaises(ValueError):
            init_project(other, first.name)
        self.assertFalse((other / "rbxstack.toml").exists())
        second = init_project(other)
        self.assertNotEqual(first.root, second.root)
        self.assertNotEqual(first.id, second.id)
        (other / "rbxstack.toml").write_bytes(before.replace(first.id.encode(), second.id.encode()))
        with self.assertRaises(ValueError):
            load(other)

    def test_reject_unowned_or_overlapping(self):
        (self.root / "Game").mkdir(parents=True)
        with self.assertRaises(ValueError):
            init_project(self.game)
        self.assertFalse((self.root / "Game" / ".rbxstack").exists())
        for unsafe in ("relative", str(self.game / "build"), str(self.base)):
            with patch.dict(os.environ, RBXSTACK_ROOT=unsafe), self.assertRaises(ValueError):
                init_project(self.game)
        self.assertFalse(self.config.exists())

    def test_reject_redirected_subdirectory(self):
        ws = init_project(self.game)
        logs = ws.meta / "logs"
        logs.rmdir()
        try:
            logs.symlink_to(self.game, target_is_directory=True)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        with self.assertRaises(ValueError):
            load(self.game)

    def test_config(self):
        init_project(self.game)
        text = self.config.read_text()
        self.config.write_text(text.replace("= 10", "= 3"))
        self.assertEqual(load(self.game).keep, 3)
        for invalid in ("-1", "true", '"1"'):
            self.config.write_text(text.replace("= 10", "= " + invalid))
            with self.assertRaises(ValueError):
                load(self.game)
