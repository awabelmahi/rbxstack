---
name: assets
description: Source, package, import and diagnose Roblox meshes, textures and companion assets, including local preview versus hosted delivery.
---

1. Find existing source files, import settings and rights records before generating replacements. Record creator, license or permission, original source, changes, dimensions and target asset slot. Keep private originals out of public history.
2. Choose a stable logical name. Store the source digest, export recipe, tool version, transform and expected dependencies alongside the asset manifest. Separate the logical key from environment-specific Roblox IDs.
3. For painted meshes, pad atlas islands for mip levels. Bake base color without lighting, mark normal and roughness inputs as data, and verify tangent direction on a curved test surface. Check seams at near and far distances.
4. Use a local QA build with a measured scale reference. Open it through the lead's shared Studio QA slot for automated import verification. For manual inspection, use the managed Playtest and preserve the owner's edits. Inspect hierarchy, pivot, materials, collision, anchored state and assembly ownership. Test from the gameplay camera. Prefer simple collision proxies where interaction allows.
5. Upload only to an authorized destination. Record moderation state and approved IDs. Verify the intended experience can load them in a fresh client without local staging. If delivery differs, inspect permissions, asset type, content fetch logs and fallback selection before changing code.

Return the manifest difference, source and import evidence, outstanding moderation and restoration instructions. Keep grants and publication separate from asset creation.
