---
name: studio
description: Build and open the latest integrated Roblox place for the owner or run isolated Studio QA on Windows. Distinguish personal previews from automated sessions.
---

Resolve the toolkit root as STACK, the checkout containing tools/studio/run.py. Run these commands from the game worktree with STACK replaced by that absolute path. A skill-only installation needs the matching toolkit checkout.

1. Inspect Git status and the integration tip. Identify the playable revision and list excluded work. Use the game's normal build command. For a basic Rojo project, create build/ and run `rojo build -o build/play.rbxlx` into a fresh filename. Never overwrite an open file.
2. For "open latest", run `python STACK/tools/studio/run.py preview build/play.rbxlx`. This starts an interactive, timestamped copy. Give the owner its path and revision. Reuse an already open matching copy. Treat interactive sessions as owner-controlled, even if the agent started them.
3. For automation use a signed-in per-user Windows Studio install and Python with pywin32. Run `python STACK/tools/studio/run.py qa build/play.rbxlx --timeout 180`. The default smoke waits for a player character. Games with custom spawning need a different scenario. Use a local, trusted build with persistence and checkout disabled.
4. For feature tests add `--scenario scenarios/shop.luau`. Keep engine scenarios outside tests/ because the starter runs those files under Lune. The file is a server-side function body injected only into the disposable copy. Wait for readiness with a deadline and assert every expectation. A normal return means pass, including returning false. Use `--clients 2` for multiplayer, asserting the required joins yourself. Add `--capture` only in single-player. Its automatic frame is taken about two seconds into client startup. Keep the scenario alive long enough for the frame to save.
5. Run one automated scenario at a time. The runner owns only its new job and descendants. Require a clean exit, unique positive test result and confirmed cleanup. Never kill Studio by image name, touch other windows or gate launches on RAM. A timeout is inconclusive. Check sign-in, Studio version and logs before retrying.

Keep output local under build/studio. Read result.json and studio.log together. A missing result, failed assertion or absent required screenshot blocks that claim. Report preview, tested revision, actual coverage and deployment separately.
