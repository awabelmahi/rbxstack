---
name: before-and-after
description: Compare matching Studio captures or Blender renders using Vercel before-and-after, prepare a PR image table or make a local side-by-side PNG.
---

## Match the scene

Record the intended change, revisions, build hashes, scene, seed, device, camera, field of view, lighting, avatar and event time. Match everything except the variable under review. Reuse good baseline evidence. Recover a missing baseline from a separate checkout without disturbing current work. Label genuinely new surfaces after-only if no comparable prior view exists.

Use the installed studio skill and its bundled runner for repeated sequential QA captures from each game checkout. Use the same project configuration and file format. Pair PNGs under the persistent workspace's `.rbxstack/captures` by report ID and source hash. Inspect framing and timing before comparing. Use a scenario-specific capture or manual Studio screenshot if startup frames miss the event. Keep Blender and Studio evidence separate.

## Generate the comparison

Resolve SKILL to this installed skill directory. Use a fresh local folder outside version control. The following command produces before.png, after.png and comparison.md with portable relative links.

```sh
python "SKILL/scripts/pair.py" before.png after.png evidence/pair-01
```

This runs `npx --yes @vercel/before-and-after@0.0.4 before.png after.png --markdown` inside the new directory, following rstack's image-pair workflow. Vercel deprecated this CLI in favor of its own agent skill. The pinned CLI's local image mode generates a table without uploading. Node.js and npm access are needed on first use. Never substitute URLs into this command because its URL mode can upload captures.

- Add `--side-by-side` for a joined comparison.png with the baseline on the left. Use `--offline` to skip npm and generate only the images. Both require FFmpeg and ffprobe.
- For a PR, use `--links BEFORE_HTTPS_URL AFTER_HTTPS_URL` with existing approved image links. This substitutes both links locally. Inspect comparison.md and append it to the PR only when authorized. Relative files will not render on a remote PR. Never publish private screenshots, use a public upload service or include signed links without explicit destination-specific approval.

Inspect the pair and report intended improvements, regressions and unknowns. For motion, align recordings to the same input and compare anticipation, contact and recovery. Still images do not establish frame rate.
