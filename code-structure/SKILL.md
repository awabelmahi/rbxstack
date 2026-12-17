---
name: code-structure
description: Design or refactor Roblox Luau boundaries for server-owned state, shared game rules, client presentation, replication and testability. Use for new systems or architecture reviews.
---

# Structure a Roblox feature

Read the Rojo mapping and follow the project's existing service conventions. Trace one player action from input to visible result. Write down which side owns every decision and which values cross the boundary.

| Responsibility | Placement | Check |
| --- | --- | --- |
| Input, animation and speculative display | LocalScript under StarterPlayerScripts or existing UI controller | Reconcile on authoritative update and clean up listeners on respawn |
| Deterministic rules needed by both sides | Pure ModuleScript under ReplicatedStorage | Run the same rule from Lune with no engine globals or Instances |
| Persistence, awards and private rules | ServerScriptService or ServerStorage | Revalidate player state, eligibility, bounds and ordering before mutations |
| Replication | Narrow events or server-set attributes | Connect listeners, read current state and tolerate late joins |

Treat any replicated module as visible to the client. Keep secrets outside the place. Accept intent such as a requested slot. Derive price, balance and entitlement on the server. Validate types, finite numbers, ranges, ownership and rate before applying actions. Handle duplicate or delayed requests without granting a reward twice.

Prefer a thin engine adapter around each reusable calculation. For a lap counter, pass the total and touched pad index into a pure transition function. Validate the character and contact in the server adapter. Publish only the resulting total. Derive HUD text locally.

Avoid cyclic requires and startup side effects. Name the owner of connections, tasks and temporary Instances. Dispose on the matching player, character or round boundary. Preserve save schema and identifiers across refactors or provide a tested migration.

Run focused transition tests, including rejected and duplicate inputs. Test late join, respawn and two clients in Studio for replicated behavior. Report which checks actually ran.
