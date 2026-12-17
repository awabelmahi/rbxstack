# Playable starter

Run to the numbered pads in order. A completed circuit increments your personal lap count. Progress lives for the session. The Rojo project name is editable independently of this example.

## Build and play

Install Python 3.10+ and [Rokit](https://github.com/rojo-rbx/rokit), inspect the pinned tools and run from this directory.

```sh
rokit install
python scripts/check.py
```

Open a fresh copy of `build/game.rbxl` in Roblox Studio and press Play. Keep edits in `src/`. The next build replaces the generated file. For live sync use `rojo serve` with a disposable Studio file and the matching Rojo plugin.

Try pad 2 first. The HUD should still point to 1. Walk across 1, 2, 3 to increment laps once and reset the target to 1. Test two clients to verify independent progress. Respawning keeps the current lap count. Leaving discards it.

## Extend

- `src/shared` contains pure Luau rules. `tests/*.luau` are Lune entry points. Each runs in isolation.
- `src/server` validates character contacts and updates player attributes. `src/client` draws the HUD.
- `python scripts/check.py` checks manifest entries, formatting and lint, analyzes pure modules and tests, runs Lune and builds with Rojo. Check engine scripts in Studio. The standard-platform analyzer omits Roblox definitions.
- `assets/manifest.json` lists tracked external inputs as objects with `path` relative to assets, `source`, `license` and lowercase `sha256`. Use `python scripts/check.py --assets-only` for paths, extensions, provenance fields and checksums. Confirm actual import and usage rights separately.

## Delivery

GitHub Issues tracks work. CI runs on pull requests and pushes to main. Use Build playtest copy to generate an artifact for another ref. Pushing an approved v-prefixed tag builds a draft GitHub release. Verify downloaded artifacts from their containing folder with `sha256sum -c SHA256SUMS`. Roblox publication is a separate authorized action.
