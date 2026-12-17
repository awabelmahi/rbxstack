---
name: review
description: "Independently assess a completed build against original acceptance criteria and drive fixes until evidence supports approval."
---

Locate the installed sibling studio skill via its SKILL.md. Use its absolute directory for <studio> or STACK. If missing, install it with npx skills add awabelmahi/rbxstack --skill studio.

# review

The lead supplies the original request, base SHA, candidate SHA, acceptance cases, artifact hashes and evidence locations to a fresh non-author agent. The reviewer reads the actual diff and relevant surrounding files in a clean checkout. Reproduce a risky behavior independently, compare matched captures and identify missing negative tests. Never edit the candidate or infer a pass from a build alone.

Return one finding per observable problem with severity, location, reproduction, expected result and verification step. Block for unmet requirements, regressions, unsafe behavior or missing required evidence. Keep taste suggestions advisory. The author can rebut with reproducible evidence. The lead adjudicates and requests a fresh independent pass if disagreement persists. After two rounds without progress, isolate the blocker and report it instead of repeating identical retries.

The reviewer supplies a JSON record outside the working tree. Example shape (replace sample values with actual evidence):

    {"revision":"<full SHA>","reviewer":"<agent identity>","decision":"approved","blockers":[],"checks":[{"criterion":"Respawn resets round","result":"pass","evidence":"Studio replay, timestamp 00:14"}]}

For rejection use decision changes_requested and list blockers. For every changed candidate rebuild, rerun affected checks and the full integration gate, then request review of that revision. From the clean game checkout run python <studio>/rbxstack.py review <record> --author <implementer>. This validates the record format and revision. The lead verifies identity, scope and evidence from the actual review. Without independent review, leave approval pending.
