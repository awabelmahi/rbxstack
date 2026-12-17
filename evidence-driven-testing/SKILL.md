---
name: evidence-driven-testing
description: Verify Roblox behavior against observable acceptance criteria and prepare reproducible evidence for independent review.
---

Locate the installed sibling studio skill via its SKILL.md. Use its absolute directory for <studio> or STACK. If missing, install it with npx skills add awabelmahi/rbxstack --skill studio.

Write a case for each changed player action. Record setup, input, expected observable outcome, failure condition and evidence source. Include one adjacent regression and at least one negative path. Use deterministic offline tests for pure calculations and Studio for runtime claims. No real purchases or production save mutations.

From the game checkout run `python STACK/scripts/run.py qa PLACE --scenario CASE.luau --timeout 180` using the installed studio skill directory for STACK and a local build for PLACE. Reuse the project QA slot for every case and wait for the previous process to exit. Record the specific .rbxstack report and capture paths with the tested hash. The QA place itself can change on the next run. Each case is a trusted Luau server function body. Use assertions, including after asynchronous events. For example, with `--clients 2` verify both players arrive:

```luau
local players = game:GetService("Players")
local deadline = os.clock() + 30
repeat task.wait(0.1) until #players:GetPlayers() >= 2 or os.clock() > deadline
assert(#players:GetPlayers() == 2, "expected two players")
```

This proves joins only. Test the actual interaction separately. Inspect the client for UI, input, animation or rendering claims. Use scenario-specific timestamps, screenshots or annotated clips and inspect warnings. Distinguish emulation, physical devices and hosted sessions. Never use a server assertion to certify visible client behavior.

For every case record revision, dirty state, place hash, environment, steps, expected and actual result, evidence location and pass/fail/blocked/unrun. Preserve failing evidence. Rebuild and rerun affected cases after fixes, then hand the exact candidate and results to the independent reviewer. A blocked case stays open even when compilation passes.
