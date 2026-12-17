# Playable starter

Run to the numbered pads in order. A completed circuit increments your personal lap count. Progress lives for the session. The Rojo project name is editable independently of this example.

## Build and play

Install Python 3.10+ and [Rokit](https://github.com/rojo-rbx/rokit), inspect the pinned tools and run from this directory.

```sh
rokit install
python scripts/check.py
```

Keep edits in `src/`. The next build replaces `build/game.rbxl`. Use the runner to open a named Playtest and press Play. Run the QA command separately for the automated smoke test. From the game root in PowerShell with RBXSTACK_HOME pointing at the installed studio skill directory, use signed-in Windows Studio and Python with `psutil` and `pywin32`. Python 3.10 also needs `tomli`.

```powershell
python "$env:RBXSTACK_HOME/scripts/run.py" preview build/game.rbxl
python "$env:RBXSTACK_HOME/scripts/run.py" qa build/game.rbxl
```

Keep the generated `rbxstack.toml` in Git. If you copied the bare template, run `python "$env:RBXSTACK_HOME/rbxstack.py" init` once before branching. Worktrees share the same Playtest and QA paths under `~/Roblox/<game name>/` or a common `RBXSTACK_ROOT` parent. The QA process exits after its test. The interactive preview belongs to the owner. Protect unsaved work and reuse the same slot after closing it. Leave the managed files and `.rbxstack` evidence outside the repository.

Try pad 2 first. The HUD should still point to 1. Walk across 1, 2, 3 to increment laps once and reset the target to 1. Test two clients to verify independent progress. Respawning keeps the current lap count. Leaving discards it.

## Extend

- `src/shared` contains pure Luau rules. `tests/*.luau` are Lune entry points. Each runs in isolation.
- `src/server` validates character contacts and updates player attributes. `src/client` draws the HUD.
- `python scripts/check.py` checks manifest entries, formatting and lint, analyzes pure modules and tests, runs Lune and builds with Rojo. Check engine scripts in Studio. The standard-platform analyzer omits Roblox definitions.
- `assets/manifest.json` lists tracked external inputs as objects with `path` relative to assets, `source`, `license` and lowercase `sha256`. Use `python scripts/check.py --assets-only` for paths, extensions, provenance fields and checksums. Confirm actual import and usage rights separately.

## Delivery

GitHub Issues tracks work. CI runs on pull requests and pushes to main. Use Build playtest copy to generate an artifact for another ref. Pushing an approved v-prefixed tag builds a draft GitHub release. Verify downloaded artifacts from their containing folder with `sha256sum -c SHA256SUMS`. Roblox publication is a separate authorized action.
