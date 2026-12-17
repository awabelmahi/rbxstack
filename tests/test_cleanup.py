import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from studio.scripts import cleanup, state, workspace


class Storage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        game = self.root / "game"
        game.mkdir()
        with patch.dict(os.environ, RBXSTACK_ROOT=str(self.root / "Studio")):
            self.ws = workspace.init_project(game, "Water Park")
        self.build = game / "build.rbxl"
        self.build.write_bytes(b"place")

    def log(self, passed):
        key = uuid4().hex
        path = self.ws.meta / "logs" / (key + ".log")
        path.write_bytes(b"check")
        cleanup.record(self.ws, key, passed)
        return path

    def test_retention(self):
        failed = self.log(False)
        changed = self.log(True)
        changed.write_bytes(b"edited")
        unknown = changed.with_name("mine.log")
        unknown.touch()
        logs = [self.log(True) for _ in range(11)]
        self.assertFalse(logs[0].exists())
        for item in [failed, changed, unknown, *logs[1:]]:
            self.assertTrue(item.exists())
        with self.assertRaises(ValueError):
            cleanup.record(self.ws, "../other", True)

    @patch.object(state, "open_pids", return_value=[])
    @patch.object(state, "launch", return_value=20)
    def test_repeated_builds(self, launch, pids):
        for mode, total in [("preview", 50), ("qa", 20)]:
            for i in range(total):
                self.build.write_bytes(str(i).encode())
                with patch("builtins.print"):
                    target = state.prepare(self.ws, mode, self.build, None)
                self.assertEqual(target.read_bytes(), self.build.read_bytes())
        self.assertEqual(len(list(self.ws.root.glob("*.rbxl*"))), 2)
        self.assertFalse(list((self.ws.meta / "staging").iterdir()))
        self.assertEqual(launch.call_count, 50)
        xml = self.build.with_suffix(".rbxlx")
        xml.write_bytes(b"xml")
        with self.assertRaises(ValueError):
            state.prepare(self.ws, "preview", xml, None)

    @patch.object(state, "open_pids", return_value=[])
    @patch.object(state, "launch", return_value=20)
    @patch.object(state, "focus")
    def test_preserve(self, focus, launch, pids):
        target = state.prepare(self.ws, "preview", self.build, None)
        pids.return_value = [20]
        state.prepare(self.ws, "preview", self.build, None)
        focus.assert_called_once_with(20)
        launch.assert_called_once()
        self.build.write_bytes(b"new")
        with self.assertRaises(RuntimeError):
            state.prepare(self.ws, "preview", self.build, None)
        self.assertEqual(target.read_bytes(), b"place")
        pids.return_value = []
        target.write_bytes(b"owner edits")
        with self.assertRaises(ValueError):
            state.prepare(self.ws, "preview", self.build, None)
        self.assertEqual(target.read_bytes(), b"owner edits")
        self.ws.slot("qa", ".rbxl").write_bytes(b"unknown")
        with self.assertRaises(ValueError):
            state.prepare(self.ws, "qa", self.build, None)
