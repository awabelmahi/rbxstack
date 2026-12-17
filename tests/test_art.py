import json
import struct
import tempfile
import unittest
from pathlib import Path

from blender.scripts.inspect_glb import inspect_glb


class ArtTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "mesh.glb"

    def make(self, count=3, upper=1):
        doc = {
            "asset": {"version": "2.0"},
            "buffers": [{"byteLength": 36}],
            "bufferViews": [{"buffer": 0, "byteLength": 36}],
            "accessors": [{"bufferView": 0, "componentType": 5126, "type": "VEC3", "count": count,
                           "min": [0, 0, 0], "max": [upper, 1, 0]}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        }
        data = json.dumps(doc).encode()
        data += b" " * (-len(data) % 4)
        self.path.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, len(data)+64, len(data), b"JSON")
                              + data + struct.pack("<I4s9f", 36, b"BIN\0", 0,0,0, 1,0,0, 0,1,0))

    def test_summary_and_budget(self):
        self.make()
        result = inspect_glb(self.path, 1)
        self.assertEqual(result["unique_mesh_triangles"], 1)
        self.assertEqual(result["primitives_without_uv"], 1)
        with self.assertRaises(ValueError):
            inspect_glb(self.path, 0)

    def test_reject_incomplete_triangles(self):
        self.make(count=2)
        with self.assertRaises(ValueError):
            inspect_glb(self.path)

    def test_reject_nonfinite(self):
        self.make(upper=float("inf"))
        with self.assertRaises(ValueError):
            inspect_glb(self.path)

    def test_reject_truncation(self):
        self.make()
        self.path.write_bytes(self.path.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            inspect_glb(self.path)
