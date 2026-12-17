"""Run with Blender in background mode. Operates in memory, never saves over the source."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_glb import inspect_glb


def sample():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, z, width, height, color in [
        ("Body", 0.5, 1, 1, (0.06, 0.35, 0.40, 1)),
        ("Trim", 0.15, 1.06, 0.11, (0.9, 0.43, 0.09, 1)),
        ("Lid", 1, 1.1, 0.16, (0.9, 0.43, 0.09, 1)),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z))
        obj = bpy.context.object
        obj.name = name
        obj.scale = (width, width, height)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width = 0.03
        bevel.segments = 2
        material = bpy.data.materials.new(name)
        material.diffuse_color = color
        obj.data.materials.append(material)


def render(out, objects):
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in objects:
        evaluated = obj.evaluated_get(deps)
        points.extend(evaluated.matrix_world @ Vector(p) for p in evaluated.bound_box)
    lo = Vector(map(min, zip(*points)))
    hi = Vector(map(max, zip(*points)))
    center, diameter = (hi + lo) / 2, (hi - lo).length
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True
    scene.render.use_compositing = scene.render.use_sequencer = False
    scene.world = bpy.data.worlds.new("Review")
    scene.world.color = (0.45, 0.45, 0.45)
    bpy.ops.object.light_add(type="SUN")
    bpy.context.object.data.energy = 3
    bpy.context.object.rotation_euler = (0.45, 0.6, 0)
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.1 * diameter
    cam.data.clip_start, cam.data.clip_end = diameter / 100, diameter * 5
    for view, offset in [("front", (0, -2, 0)), ("side", (2, 0, 0)), ("angle", (1, -2, 1))]:
        cam.location = center + diameter * Vector(offset)
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{view}.png")
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Render cancelled")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--sample", action="store_true")
parser.add_argument("--budget", type=int)
parser.add_argument("--no-render", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
if args.sample:
    sample()
elif not bpy.data.filepath:
    parser.error("Load a .blend or specify --sample")
meshes = [o for o in bpy.context.visible_objects if o.type == "MESH" and not o.hide_render]
if not meshes:
    parser.error("No visible renderable meshes")
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
target = out / "model.glb"
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:
    obj.select_set(True)
if set(bpy.context.selected_objects) != set(meshes):
    raise RuntimeError("Unlock mesh selection in the source scene")
if "FINISHED" not in bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB",
        use_selection=True, export_apply=True, export_animations=False):
    raise RuntimeError("Export cancelled")
report = inspect_glb(target, args.budget)
report.update(blender=bpy.app.version_string, sha256=hashlib.sha256(target.read_bytes()).hexdigest())
if not args.no_render:
    render(out, meshes)
(out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
