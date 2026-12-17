---
name: before-and-after
description: Compare a Roblox visual change using matching real Studio captures or Blender renders. Use for art, environment, UI, animation and camera changes.
---

Before editing, specify what should change and what should remain fixed. Record both revisions, build hashes, scene, seed, device, camera transform, field of view, lighting, viewport, avatar and event time. Lock all except the variable under review. If the change already exists, reproduce the base from a clean isolated checkout. Never reset the owner's work to obtain a baseline.

For startup changes run the same `python STACK/tools/studio/run.py qa PLACE --capture` against each local build. STACK is the toolkit checkout. Verify the camera and content visually. Startup timing is approximate and Studio's temporary capture storage varies across releases. If frames are missing or mismatched, use an explicit manual Studio capture at the same event. For later events use the project's capture fixture or a manual capture directly. Keep Blender renders and Studio evidence separate.

With FFmpeg and ffprobe on PATH run `python STACK/tools/capture/compare.py before.png after.png comparison.png`. It requires equal dimensions and writes the baseline on the left. Keep the originals. For motion, align recordings on the same input and compare anticipation, contact and recovery frames. Do not infer performance from screenshots.

Inspect the pair yourself. State the improvement, unintended changes and remaining uncertainty. For a new surface without a baseline, show the prior entry point or label the result after-only. Keep raw captures private unless sharing was authorized.
