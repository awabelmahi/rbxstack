---
name: studio
description: Build and open the latest integrated Roblox place for the owner or run isolated Studio QA on Windows. Distinguish personal previews from automated sessions.
---

Resolve STACK as the directory containing this installed SKILL.md. Run these commands from the game worktree with STACK replaced by that absolute path.

1. Inspect the integration tip and identify the revision to play. List excluded work. Use the project's normal build command, such as `python scripts/check.py`. Use the built place as input to the runner. Never open a timestamped artifact or a branch-specific copy directly in Studio.
2. For "open latest", run `python STACK/scripts/run.py preview build/game.rbxl`. Give the owner the actual Playtest path and revision. Reuse a matching session. If an older preview is busy, leave it open and report that the new build is ready for refresh after saving and closing. Treat interactive sessions as owner-controlled.
3. For automation, run `python STACK/scripts/run.py qa build/game.rbxl --timeout 180`. The default smoke waits for a player character. Games with custom spawning need a different scenario. Use a local, trusted build with persistence and checkout disabled.
4. For feature tests add `--scenario scenarios/shop.luau`. Keep engine scenarios outside tests/ because the starter runs those files under Lune. The file is a server-side function body injected only into the QA session. Wait for readiness with a deadline and assert every expectation. A normal return means pass, including returning false. Use `--clients 2` for multiplayer, asserting the required joins yourself. Add `--capture` only in single-player. Its automatic frame is taken about five seconds after game load. Keep the scenario alive long enough for the frame to save.
5. Run one automated scenario at a time. The runner owns only its new job and descendants. Require a clean exit, unique positive test result and confirmed cleanup. Never kill Studio by image name, touch other windows or gate launches on RAM. A timeout is inconclusive. Check sign-in, Studio version and logs before retrying.

## Workspace checks

Use signed-in Windows Studio and Python with psutil and pywin32. Run `python STACK/rbxstack.py doctor` from the game root. For a new game keep the generated rbxstack.toml. For an authorized existing project without a config, run `python STACK/rbxstack.py init --name "Game Name"` once and commit the config. Every worktree uses that same project UUID, name and local workspace parent. Do not initialize each branch separately.

By default the project directory is `~/Roblox/<safe game name>/`. RBXSTACK_ROOT overrides the parent. Only the named Playtest and QA files go into Studio. Each slot retains its original format, either .rbxl or .rbxlx. Use the matching format in the build command. Stop on conflicts, ambiguous ownership or saved changes. Never bypass protection by changing paths, editing state or removing a lock.

Read `.rbxstack/reports/<id>/result.json` with `.rbxstack/logs/<id>.log` and any `.rbxstack/captures/<id>/` frames. A missing result, failed assertion or absent required screenshot blocks that claim. The cleanup policy keeps the latest configured number of unchanged successful logs. Preserve failed runs, captures and recovery data. Report preview, tested revision, actual coverage and deployment separately.
