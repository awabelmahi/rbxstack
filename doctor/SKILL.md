---
name: doctor
description: "Diagnose Roblox tool discovery, pinned tool versions, build setup or missing agent capabilities without changing the machine."
---

Locate the installed sibling studio skill via its SKILL.md. Use its absolute directory for <studio> or STACK. If missing, install it with npx skills add awabelmahi/rbxstack --skill studio.

# doctor

From the game directory run python <studio>/rbxstack.py doctor. Compare PATH results with rokit.toml. Check actual versions from the game directory because a Rokit shim can exist without a usable pinned binary. Resolve Blender and Studio from installed locations when absent from PATH. Check Git remotes, gh auth status without exposing tokens, and whether the host supports independent agents.

For Studio check psutil, pywin32 and the signed-in Windows session. Compare the reported workspace to the project's rbxstack.toml and RBXSTACK_ROOT. Look for inconsistent names, project IDs and file formats across worktrees, duplicate processes and locks that disagree with live sessions. Report conflicts without modifying the config, clearing Studio history, deleting locks or terminating windows.

Reproduce the smallest failing step, separating missing dependencies, unsupported OS, unavailable UI sessions and denied access. Use existing approved setup before requesting credentials. Never dump environment variables. Report only blockers relevant to the task and the next corrective command. A missing optional art tool should not block pure Luau tests.
