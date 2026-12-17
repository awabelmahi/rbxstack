---
name: resume
description: "Resume interrupted work, recover after a crash or identify the latest playable build from Git and GitHub."
---

# resume

Check Git status, worktrees, origin, active agent work and open issues and PRs. Compare local, remote, integrated, Studio-tested and deployed revisions separately. Inspect the latest issue handoff, CI results and artifact hashes. A closed issue or an old prompt does not authorize new work. If there are no open issues, state that nothing is tracked and follow the latest owner request.

After a crash inspect unfinished diffs, the workspace's .rbxstack/state.json and live Studio sessions before relaunching. Use the project config and doctor to identify the existing workspace. Check actual slot contents and process ownership before trusting previous state. Preserve uncertain files, locks and sessions for diagnosis. Preserve unique local assets. Resume from the first missing acceptance case on the assigned branch. For "open latest" build the newest integrated revision, invoke the Studio runner in preview mode on the existing Playtest path, identify pending specialist changes and state which SHA actually opened. If an older preview is still in use, report the pending refresh. Never describe it as deployed without a verified deployment record.
