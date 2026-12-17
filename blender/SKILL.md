---
name: blender
description: Create and inspect original Blender meshes for Roblox, render reference angles, and export a static GLB from a trusted scene.
---

Establish a target size in studs, pivot, primary camera, style reference and mesh budget from the game. Make a separate working scene. Block out proportions against an avatar, then inspect silhouette before building detail. Use bevels where edges catch light, UVs for painted detail and separate simple geometry for collision. Apply scale before baking. Check outward normals, doubled vertices, texture seams and material paths.

## Headless review

Use Blender 4.5 LTS. Run from this installed skill directory or replace the script paths with absolute paths. Give each invocation a fresh output directory.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/export.py -- --sample --out build/sample --budget 1000
blender -b --factory-startup --disable-autoexec prop.blend --python-exit-code 1 -P scripts/export.py -- --out build/prop-01
python scripts/inspect_glb.py build/prop-01/model.glb
```

The sample generates a beveled crate. For a real prop, use a dedicated scene in Object Mode with only the intended selectable, visible, renderable meshes. Realize instances, convert curves and remove unrelated lights or render-only objects. The exporter applies modifiers and excludes animation. Use a separate rig export workflow for skinned assets. Optional --budget limits unique mesh triangles. Use --no-render only for a geometry check.

Inspect front.png, side.png and angle.png for silhouette, apparent weight, intersections and shading. These depict the source scene. Require a successful exit and report.json, then verify the model in the managed Studio Playtest or an automated QA build. Check scale, orientation, pivot, materials and collision. The report checks GLB structure and accessor metadata. It cannot confirm binary vertex integrity, instance costs or runtime appearance. Record Blender version, hash and observed issues. Keep source scenes and exports in the project's designated asset storage.
