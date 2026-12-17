---
name: ship
description: "Integrate approved Roblox changes, verify CI and hand over the exact tested build through GitHub."
---

# ship

Inspect the clean candidate, original issue and independent review record. Validate the record with python <toolkit>/rbxstack.py review <record> --author <implementer>. Verify actual reviewer provenance and complete acceptance coverage. Check the candidate includes every specialist contribution. Preserve artifact hash, baseline comparison, Studio evidence and remaining limitations.

Push the authorized branch and open or update its PR. Include issue, tested SHA, checks, evidence, risks and rollback revision. Confirm required CI passed on the exact reviewed candidate. If base movement or a merge creates a different candidate, test and review it before promotion under repo rules. Never force-push. Confirm remote and local target tips. Close the issue only when its own acceptance criteria are satisfied.

Give the owner the playable artifact and SHA. Reconcile disposable worktrees after checking untracked and ignored files. Roblox deployment requires its own authorization.
