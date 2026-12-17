---
name: new-game
description: "Scaffold a new Roblox game with Rojo, GitHub workflows and a playable starting place. Use for a new project, never to reset an existing checkout."
---

# new-game

Identify the new directory and the first action a player should be able to perform. Find the rbxstack checkout from the session or RBXSTACK_HOME. Run python <toolkit>/rbxstack.py new <new-directory> --name "<display name>". Refuse overlap with an existing game. Inspect the generated project instructions.

In the new directory initialize Git if wanted, install pinned tools with rokit install and run python scripts/check.py. Verify build/game.rbxl opens and the player's first action works in Studio when available. Keep fixture art separate from production. Report the build path and verification level.

When repository setup is authorized, verify the intended owner, create a private repo, push the baseline, and make the first milestone about the playable loop. Track future features in GitHub Issues. Bind Roblox IDs only after the owner designates a target. Never inherit a previous game's key or publishing settings.
