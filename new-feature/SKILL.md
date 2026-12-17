---
name: new-feature
description: "Start a feature, fix or documentation change in a clean isolated checkout. Coordinate implementation through independent review and delivery."
---

# new-feature

For read-only investigation use the current checkout. For edits inspect status, worktrees, remotes and live GitHub scope. Reuse the assigned worktree for this exact task. Otherwise fetch the target branch, record its SHA and create a named feature worktree from that SHA using the host's native isolation when available. Avoid switching a busy checkout, resetting files or nesting branches by accident. Keep dependent work on its agreed base.

Carry the existing rbxstack.toml into the feature worktree unchanged. Send trusted, locally built places to the lead for sequential testing through the shared QA slot. Never create a Studio path named for the branch, scenario or commit.

Write testable player outcomes and exclusions on the issue when authorized. For a lane-change fix, specify the input, speed, expected final lane and an adjacent collision that must still fail. Reproduce on the base. Capture a matched baseline for visual work.

Split independent work by file ownership. Add a regression case, implement, run the project checks and commit focused changes. Integrate dependencies and test the combined build. For each completed candidate use an independent reviewer with the original criteria, base and head SHAs, diff and test evidence. Resolve blockers, rebuild and re-review every changed revision. No reviewer available means awaiting review. Use ship only after approval. Keep deployment separate.
