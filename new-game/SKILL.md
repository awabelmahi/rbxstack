---
name: new-game
description: "Scaffold a new Roblox game with Rojo, GitHub workflows and a playable starting place. Use for a new project, never to reset an existing checkout."
---

Locate the installed sibling studio skill via its SKILL.md. Use its absolute directory for <studio> or STACK. If missing, install it with npx skills add awabelmahi/rbxstack --skill studio.

# new-game

Identify the new directory and the first action a player should be able to perform. Run `python <studio>/rbxstack.py new <new-directory> --name "<display name>"`. Refuse overlap with an existing game. Inspect the generated project instructions. The generator initializes a Studio workspace and writes rbxstack.toml. Keep the generated project ID and display name stable. Include the config in the initial commit so every worktree shares one workspace. To adopt an existing game under owner authorization, run `python <studio>/rbxstack.py init --name "<game name>"` once from its root instead of scaffolding over it.

In the new directory initialize Git if wanted, install pinned tools with rokit install and run python scripts/check.py. Verify the first player action using `python <studio>/scripts/run.py preview build/game.rbxl` from that directory when Studio is available. Use the same runner in qa mode for automated scenarios. Keep fixture art separate from production. Report the build path and verification level.

When repository setup is authorized, verify the intended owner, create a private repo, push the baseline, and make the first milestone about the playable loop. Track future features in GitHub Issues. Bind Roblox IDs only after the owner designates a target. Never inherit a previous game's key or publishing settings.
