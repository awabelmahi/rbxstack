---
name: optimize
description: Profile Roblox runtime bottlenecks and validate measurable improvements across client, server, network and rendering.
---

Choose a reproducible route, seed, player count, graphics level and device. Define the target metric and allowable visual tradeoff. Warm assets for steady-state measurements and record cold loading separately. Run repeated baseline samples with the same capture duration.

Use Studio profiling tools to isolate the expensive frame or subsystem. Label hot Luau sections with balanced debug.profilebegin and debug.profileend calls during diagnosis. Distinguish frame time spikes, server simulation cost, GPU overdraw and replication traffic. Record median and 95th percentile frame times when raw samples exist. A single FPS screenshot cannot establish a trend.

Change one cause per comparison. Examples include disconnecting stale callbacks, reducing repeated spatial queries, replacing per-frame UI updates with events, simplifying decorative collision, and reducing layered transparency. Keep authority and gameplay timing intact.

Repeat the route and compare identical camera captures. Verify join, reset, streaming transitions and a busy scene. Report sample counts, units, device, improvement, regressions and uncertainty. Revert speculative complexity without a measured benefit. Never gate Studio launches on available system memory.
