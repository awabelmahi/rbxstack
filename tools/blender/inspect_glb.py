"""Inspect the indexed and nonindexed triangle primitives in a Blender GLB."""
import argparse
import json
import math
import struct
from pathlib import Path


def inspect_glb(path, budget=None):
    with Path(path).open("rb") as src:
        raw = src.read(20)
        if len(raw) != 20:
            raise ValueError("Incomplete GLB header")
        magic, version, size, length, kind = struct.unpack("<4sIII4s", raw)
        if (magic, version, kind) != (b"glTF", 2, b"JSON") or size != Path(path).stat().st_size:
            raise ValueError("Expected a complete GLB 2.0 file")
        if length % 4 or length + 28 > size:
            raise ValueError("Invalid GLB chunk sizes")
        doc = json.loads(src.read(length))
        binary, kind = struct.unpack("<I4s", src.read(8))
        if kind != b"BIN\0" or binary + length + 28 != size:
            raise ValueError("Invalid binary chunk")
    if doc["asset"]["version"] != "2.0" or not 0 < doc["buffers"][0]["byteLength"] <= binary:
        raise ValueError("Invalid GLB metadata")
    accessors = doc["accessors"]

    def accessor(index, kind):
        if type(index) is not int or not 0 <= index < len(accessors):
            raise ValueError("Invalid accessor index")
        obj = accessors[index]
        if obj["type"] != kind or type(obj["count"]) is not int or obj["count"] <= 0:
            raise ValueError("Unexpected accessor")
        return obj

    triangles = 0
    missing_uv = 0
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4:
                raise ValueError("Only triangles supported")
            pos = accessor(prim["attributes"]["POSITION"], "VEC3")
            low, high = pos["min"], pos["max"]
            if len(low) != 3 or len(high) != 3 or not all(map(math.isfinite, low + high)):
                raise ValueError("Nonfinite or missing position bounds")
            if any(a > b for a, b in zip(low, high)) or low == high:
                raise ValueError("Invalid position bounds")
            count = accessor(prim["indices"], "SCALAR")["count"] if "indices" in prim else pos["count"]
            if count % 3:
                raise ValueError("Incomplete triangles")
            triangles += count // 3
            missing_uv += "TEXCOORD_0" not in prim["attributes"]
    if not triangles or (budget is not None and triangles > budget):
        raise ValueError(f"Invalid triangle total {triangles}, budget {budget}")
    return dict(meshes=len(doc["meshes"]), unique_mesh_triangles=triangles,
                primitives_without_uv=missing_uv, bytes=size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--budget", type=int)
    args = parser.parse_args()
    print(json.dumps(inspect_glb(args.path, args.budget), indent=2))
