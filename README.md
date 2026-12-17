# rbxstack

[![CI](https://github.com/awabelmahi/rbxstack/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/awabelmahi/rbxstack/actions/workflows/check.yml)
[![20 skills](https://img.shields.io/badge/skills-20-2563eb)](#skills)
![Roblox](https://img.shields.io/badge/Roblox-111827?logo=roblox&logoColor=white)
![Luau](https://img.shields.io/badge/Luau-0369a1?logo=luau&logoColor=white)

**Agent skills for Roblox development.** Start a game from a playable template, build features in Luau, test them in Roblox Studio, and review changes with side-by-side screenshots.

## Installation

Run this command with Node.js installed, then choose your agent and the skills you want.

```sh
npx skills add awabelmahi/rbxstack
```

The [Skills CLI](https://github.com/vercel-labs/skills) supports Codex, Claude Code, Cursor, and other compatible agents. The skills include their scripts and templates. For a new game, select both `new-game` and `studio`.

To install just the Studio runner and project template, use

```sh
npx skills add awabelmahi/rbxstack --skill studio
```

## Quick start

Try one of these prompts in your coding agent. The examples use Codex’s `$skill` syntax. You can also ask your agent to use a skill by name.

| Goal | Prompt |
| --- | --- |
| Start a game | `$new-game Create a multiplayer checkpoint racer. Build the starter and open it in Studio.` |
| Open an existing game | `$studio Set up this project and open the latest build without replacing my source files.` |
| Add a feature | `$new-feature Add a personal best lap time. Test two players and request independent review.` |
| Create an asset | `$blender Model a low-poly food truck, render three angles, and export a static GLB.` |
| Compare a change | `$before-and-after Compare the old and new lap timer at the same viewport size.` |

## Skills

### Development

| Skill | What it does |
| --- | --- |
| [new-game](new-game/SKILL.md) | Scaffold a Rojo game with a playable starter, tests, and GitHub workflows |
| [new-feature](new-feature/SKILL.md) | Isolate a change in a Git worktree and define how to verify it |
| [orchestrate](orchestrate/SKILL.md) | Assign specialist agents distinct responsibilities and integrate their work |
| [code-structure](code-structure/SKILL.md) | Separate game rules, server authority, and client presentation |
| [resume](resume/SKILL.md) | Recover unfinished work from Git branches and GitHub issues |
| [doctor](doctor/SKILL.md) | Diagnose missing tools and Studio workspace conflicts |

### Creative production

| Skill | What it does |
| --- | --- |
| [blender](blender/SKILL.md) | Render multiple views and validate static GLB exports |
| [assets](assets/SKILL.md) | Track sources and check scale, materials, and imports |
| [animation](animation/SKILL.md) | Plan rigs and test movement transitions |
| [roblox-ui](roblox-ui/SKILL.md) | Design layouts for touch, keyboard, and gamepad |
| [audio](audio/SKILL.md) | Prepare sound cues and verify playback in game |
| [monetization](monetization/SKILL.md) | Implement purchases and test entitlements with isolated fixtures |

### Testing and quality

| Skill | What it does |
| --- | --- |
| [studio](studio/SKILL.md) | Reuse separate playtest and automated QA files across branches |
| [before-and-after](before-and-after/SKILL.md) | Generate a Markdown comparison with Vercel’s CLI or a side-by-side PNG offline |
| [evidence-driven-testing](evidence-driven-testing/SKILL.md) | Reproduce gameplay issues and record what actually happened |
| [review](review/SKILL.md) | Have an independent reviewer check the exact commit and verify fixes |
| [unslop](unslop/SKILL.md) | Find and fix awkward controls, inconsistent visuals, and unfinished interactions |
| [optimize](optimize/SKILL.md) | Profile bottlenecks and measure improvements under matching conditions |

### Delivery

| Skill | What it does |
| --- | --- |
| [ship](ship/SKILL.md) | Match the reviewed build to GitHub CI and integrate the tested revision |
| [publish](publish/SKILL.md) | Back up a private place and verify an authorized Roblox deployment |

## Workflow

```mermaid
flowchart LR
    A[Plan] --> B[Build]
    B --> C[Playtest]
    C --> D[Review]
    D -->|Changes requested| B
    D -->|Approved| E[Ship to GitHub]
    E -.->|If authorized| F[Publish privately]
```

For a visual change, capture the original scene before editing. Repeat the same interaction after the build, then give the reviewer both captures, the test results, and the commit to inspect. Independent review requires an agent that can delegate or a separate reviewer.

Shipping to GitHub leaves the Roblox experience unchanged. [Private deployment](studio/templates/project/DEPLOY.md) is disabled by default and requires explicit authorization.

## Toolchain

Ask your agent to run `doctor` to check which tools you need for your task.

| Task | Tools |
| --- | --- |
| Build a game | Python 3.11+ and [Rokit](https://github.com/rojo-rbx/rokit) for pinned tools including Rojo and Wally |
| Check Luau code | StyLua, Selene, Luau LSP, and Lune |
| Automate playtests | Windows, a signed-in Roblox Studio session, psutil, and pywin32 |
| Produce 3D assets | Blender 4.5 LTS and Python |
| Compare screenshots | Vercel Before and After, or FFmpeg and ffprobe for offline PNGs |
| Build and deliver | GitHub Actions and optional Roblox Open Cloud access |

## Contributing

[Open an issue](https://github.com/awabelmahi/rbxstack/issues/new) to propose a skill or report a problem. For a pull request, follow the [contribution guide](AGENTS.md) and include a concrete example that demonstrates the change.
