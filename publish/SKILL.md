---
name: publish
description: "Prepare or perform a separately authorized private Roblox place deployment with rollback preservation and download verification."
---

# publish

Confirm the owner authorized the exact private universe and start place for this deployment. Check the artifact SHA-256 against reviewed build evidence and reconcile newer Studio changes. Use a secret provider scoped to this game. Never pass a key in arguments, logs or files. Refuse public targets, unknown visibility and unrelated experiences.

Run python scripts/private_publish.py --help in a scaffolded game. First use its backup mode and inspect the downloaded rollback artifact. Use publish mode only against that same unchanged baseline and reviewed artifact. Keep the backup outside Git. If the request times out, query the target and compare downloads before considering a retry. Never automatically replay an uncertain write or roll back without authorization.

Report version, commit, hashes and verification state on the authorized deployment record. Verify behavior separately in a hosted client. Do not infer visual or commerce parity from a successful upload.
