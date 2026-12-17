"""Smoke the bundled comparison without hitting the network in CI."""
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "before-and-after/scripts/pair.py"
SPEC = importlib.util.spec_from_file_location("pair", SCRIPT)
pair = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pair)


class VercelTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.before = root / "one.png"
        self.after = root / "two.png"
        self.out = root / "visual evidence"
        self.header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        for path in (self.before, self.after):
            path.write_bytes(self.header + struct.pack(">II", 640, 480))

    @patch.object(pair.shutil, "which", return_value="npx")
    @patch.object(pair.subprocess, "check_output", return_value="![Before](before.png) ![After](after.png)")
    def test_local_pair_only(self, mock, _which):
        pair.pair(self.before, self.after, self.out)
        mock.assert_called_once_with(["npx", "--yes", "@vercel/before-and-after@0.0.4",
                                      "before.png", "after.png", "--markdown"],
                                     cwd=self.out, text=True, encoding="utf8")
        self.assertEqual((self.out / "comparison.md").read_text(), mock.return_value)
        with self.assertRaises(FileExistsError):
            pair.pair(self.before, self.after, self.out)

    @patch.object(pair.shutil, "which", return_value="npx")
    @patch.object(pair.subprocess, "check_output", return_value="![Before](before.png) ![After](after.png)")
    def test_substitute_only_after_local_generation(self, mock, _which):
        links = ["https://example.org/a.png", "https://example.org/b.png"]
        pair.pair(self.before, self.after, self.out, links=links)
        for link in links:
            self.assertNotIn(link, mock.call_args.args[0])
            self.assertIn(link, (self.out / "comparison.md").read_text())

    @patch.object(pair.subprocess, "check_output")
    def test_invalid_input_never_reaches_vercel(self, mock):
        for data in (b"invalid image", self.header + struct.pack(">II", 100, 100)):
            self.after.write_bytes(data)
            with self.assertRaises(ValueError):
                pair.pair(self.before, self.after, self.out)
        mock.assert_not_called()
        self.assertFalse(self.out.exists())
