# Optional private deployment

Disabled by default. Use a private repository and an existing private start place. Verify the reviewed main commit, its passing push CI run, and the downloaded game.rbxl SHA-256. Reconcile unpublished Studio work first. Check the [Roblox publishing limitations](https://create.roblox.com/docs/cloud/guides/usage-place-publishing). Keep local-only data, test grants and QA drivers out of delivery builds.

For GitHub Actions set up a protected roblox-private environment restricted to main with an owner approval rule where available. Configure ROBLOX_UNIVERSE_ID and ROBLOX_PLACE_ID as variables, ROBLOX_API_KEY as an environment secret scoped to this experience. Require appropriate read, download and publish access. Set repository variable ENABLE_PRIVATE_DEPLOY to true only after reviewing the workflow and restricting access. Never use an untrusted branch. Manually dispatch Private deployment on main with the push CI run ID and reviewed binary digest. It stores rollback as a private artifact before attempting the write. Preserve a separate copy before artifact retention expires.

For local use, supply those three values through an approved process environment. Run from the project root with a new backup directory outside the checkout.

```sh
python scripts/private_publish.py backup ../rollback-001
python scripts/private_publish.py publish ../rollback-001 --artifact build/game.rbxl --sha256 REVIEWED_SHA256
```

The client checks the private start place, compares current bytes to the backup, submits one binary version and downloads that version for byte comparison. Avoid concurrent edits. Roblox offers no atomic lock here. Unrecognized responses, changed bytes or unsupported delivery redirects stop the workflow. A failed verification can follow a successful write. Inspect version history before any retry. For recovery get separate authorization, back up the new current state to a different directory and review the previous binary as the recovery candidate. Never automate a second write on failure.
