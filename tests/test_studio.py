import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "before-and-after/scripts"))
from compare import compare, dimensions
sys.path.pop(0)
from studio.scripts.run import driver, frames, passed


class StudioTests(unittest.TestCase):
    def test_result_requires_positive_evidence(self):
        self.assertTrue(passed("log\nRBXSTACK PASS\n", 0))
        for log, code in [("", 0), ("RBXSTACK PASS", 1), ("RBXSTACK PASS\nRBXSTACK FAIL", 0),
                          ("RBXSTACK PASSING", 0)]:
            self.assertFalse(passed(log, code))

    def test_driver(self):
        self.assertIn("ExecuteMultiplayerTestAsync(2", driver("", 2))
        self.assertIn("ExecutePlayModeAsync", driver("assert(true)"))
        self.assertIn("CaptureScreenshot", driver("", capture=True))
        with self.assertRaises(ValueError):
            driver("]====]")

    def test_only_owned_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("wob-32000001", "wob-321000001", "wob-33000001"):
                (root / name).write_bytes(b"\x89PNGIEND\xaeB`\x82")
            frames(root, 32, 0, root)
            self.assertEqual([p.name for p in root.glob("*.png")], ["000001.png"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b, out = [Path(tmp) / name for name in ("a.png", "b.png", "out.png")]
            for image, color in ((a, "red"), (b, "blue")):
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                f"color=c={color}:s=32x16", "-frames:v", "1", str(image)], check=True)
            compare(a, b, out)
            self.assertEqual(dimensions(out), (64, 16))
            with self.assertRaises(ValueError):
                compare(a, out, b)

    @unittest.skipUnless(os.name == "nt" and importlib.util.find_spec("win32job"), "requires pywin32")
    def test_disposable_job(self):
        from studio.scripts.lifetime import session
        import win32event
        import win32api
        import win32con
        with session([sys.executable, "-c", "import time; time.sleep(30)"]) as (_, pid):
            handle = win32api.OpenProcess(win32con.SYNCHRONIZE, False, pid)
        try:
            self.assertEqual(win32event.WaitForSingleObject(handle, 1000), 0)
        finally:
            handle.Close()
