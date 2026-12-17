---
name: roblox-ui
description: Design and verify responsive Roblox menus, HUDs and input flows for touch, keyboard, mouse and gamepad.
---

Start with the player action, current state, expected feedback and recovery path. Inspect existing components and tokens. Preserve the project's UI framework. Sketch loading, success, empty, disabled and error states before adding decoration.

Use safe areas and explicit anchors. Let layout containers manage siblings, constrain extreme aspect ratios, and measure localized strings. Check wrapping and scrolling at the smallest supported viewport. Keep touch targets clear of movement controls. Bind the same action across input modes and prevent duplicate activation. On modal open, set controller focus and block underlying actions. Restore focus and input when dismissed, including after respawn.

Verify on narrow portrait if supported, landscape phone, desktop and television-style viewports. Navigate a full task using each supported input. Test back, rapid taps, delayed server responses, price changes and interruption. Capture matching before/after states with real content. Separate emulation from physical-device checks. Flag inaccessible controls and unreadable information before cosmetic changes.
