---
name: animation
description: Rig Roblox characters, author motion clips and diagnose playback, blending, attachments or replication issues.
---

Identify rig type, skeleton hierarchy, rest pose, contact points and who owns movement. Preserve required joint names and attachment axes. In Blender, check deformation at extreme poses, normalize weights, inspect stray influences and bake constrained motion onto the export skeleton. Use an animation-capable export preserving armatures and keyframes. The static mesh exporter discards clips.

For locomotion, key contact, loading, passing and push-off. Measure distance per cycle against in-game velocity and adjust cadence to prevent foot sliding. Use in-place motion when simulation drives displacement. Match first and last pose and velocity for loops. Mark impact frames for local sounds and effects. Authoritative gameplay timing belongs to the simulation.

Test on the target Animator with intentional priority, fade duration and cancellation. Reuse loaded tracks per rig. Disconnect marker listeners and clear tracks on character replacement. Check interruption mid-clip, rapid transitions, respawn and remote observers. Compare the same timecodes from side and player cameras. Report any replication or permission checks that only ran locally.
