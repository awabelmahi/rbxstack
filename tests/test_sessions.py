from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from studio.scripts import sessions


class Denied(Exception):
    pass


class Sessions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.slot = Path(temp.name).resolve() / "Sample - Playtest.rbxl"
        self.slot.write_bytes(b"fixture")
        self.proc = Mock(pid=62, info={"name": "RobloxStudioBeta.exe"})
        self.proc.is_running.return_value = True
        self.proc.cmdline.return_value = ["RobloxStudioBeta.exe", str(self.slot)]
        api = SimpleNamespace(process_iter=lambda _: [self.proc], NoSuchProcess=ProcessLookupError,
                              AccessDenied=Denied)
        for p in (patch.object(sessions, "_psutil", return_value=api),
                  patch.object(sessions, "_windows", return_value=[]),
                  patch.dict(sessions._verified, clear=True)):
            p.start()
            self.addCleanup(p.stop)

    def test_direct_qa_and_startup(self):
        for args in [[str(self.slot)], ["--localPlaceFile", str(self.slot)],
                     ["--localPlaceFile=" + str(self.slot)], [self.slot.name]]:
            self.proc.cwd.return_value = str(self.slot.parent)
            self.proc.cmdline.return_value = ["Studio"] + args
            self.assertEqual(sessions.open_pids(self.slot), [62])
        self.proc.cmdline.return_value = []
        with self.assertRaises(RuntimeError):
            sessions.open_pids(self.slot)

    def test_distinct_locations_and_locks(self):
        other = self.slot.parent / "other" / self.slot.name
        self.assertEqual(sessions.open_pids(other), [])
        lock = Path(str(self.slot) + ".lock")
        lock.touch()
        self.assertEqual(sessions.open_pids(self.slot), [62])
        self.proc.cmdline.return_value = ["Studio"]
        with self.assertRaises(RuntimeError):
            sessions.open_pids(self.slot)
        self.assertTrue(lock.is_file())

    def test_process_access(self):
        self.proc.cmdline.side_effect = Denied()
        with self.assertRaises(RuntimeError):
            sessions.open_pids(self.slot)
        self.proc.cmdline.side_effect = ProcessLookupError()
        self.assertEqual(sessions.open_pids(self.slot), [])
        self.proc.info["name"] = "unrelated.exe"
        self.proc.cmdline.side_effect = AssertionError()
        self.assertEqual(sessions.open_pids(self.slot), [])

    def test_process_lock_contention_and_recovery(self):
        mutex = self.slot.parent / "slot.lck"
        code = ("from studio.scripts.sessions import locked\nfrom pathlib import Path\n"
                "import sys\ntry:\n    with locked(Path(sys.argv[1])): pass\n"
                "except RuntimeError: sys.exit(9)\n")

        def attempt():
            return subprocess.run([sys.executable, "-c", code, str(mutex)],
                                  cwd=Path(__file__).resolve().parents[1], timeout=15).returncode

        with sessions.locked(mutex):
            self.assertEqual(attempt(), 9)
        self.assertEqual(attempt(), 0)
        self.assertEqual(self.slot.read_bytes(), b"fixture")

    def test_launch_path(self):
        with patch.object(sessions.subprocess, "Popen") as popen:
            popen.return_value.pid = 62
            self.assertEqual(sessions.launch(Path("editor.exe"), self.slot), 62)
            popen.assert_called_once_with(["editor.exe", str(self.slot)])
