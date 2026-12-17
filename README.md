# rbxstack

20 agent skills for Roblox development. Start a game, build features in isolated worktrees, playtest in Studio, and review changes with screenshots.

## Install

```sh
npx skills add awabelmahi/rbxstack
```

Choose your coding agent and select all skills. The Studio runner, game template, Blender scripts and comparison tools come with the skills. No separate clone or environment variable is required.

Want just the Studio workflow? Run `npx skills add awabelmahi/rbxstack --skill studio`.

## Try it

**Starting a game**

> Use new-game to make a checkpoint racer called Beacon Circuit. Build the starter and open it in Studio.

**Already have a game?**

> Use studio to set up this project without replacing my source. Open the latest build and reuse it when I ask again.

**Shipping a feature**

> Use new-feature to add a lap timer. Capture the same scene before and after, test two players, and have a second agent review the build.

## Skills

| Skill | What it does |
| --- | --- |
| [new-game](new-game/SKILL.md) | Start with a playable Rojo game, tests and GitHub workflows |
| [new-feature](new-feature/SKILL.md) | Turn a request into an isolated change with acceptance tests |
| [orchestrate](orchestrate/SKILL.md) | Divide work among specialists and integrate their changes |
| [studio](studio/SKILL.md) | Open the latest build or run one automated scenario at a time |
| [before-and-after](before-and-after/SKILL.md) | Compare Studio captures or Blender renders with Vercel’s image table |
| [evidence-driven-testing](evidence-driven-testing/SKILL.md) | Reproduce a gameplay issue and record the result |
| [review](review/SKILL.md) | Get an independent assessment of the exact commit and recheck fixes |
| [unslop](unslop/SKILL.md) | Find rough edges in gameplay, art and interface details |
| [blender](blender/SKILL.md) | Render review angles and export a checked static GLB |
| [assets](assets/SKILL.md) | Track sources, import settings and asset quality |
| [animation](animation/SKILL.md) | Plan rigs, transitions and motion tests |
| [roblox-ui](roblox-ui/SKILL.md) | Check interface layouts and input across devices |
| [audio](audio/SKILL.md) | Prepare cues and verify playback |
| [code-structure](code-structure/SKILL.md) | Separate game rules, server authority and client presentation |
| [monetization](monetization/SKILL.md) | Design purchases and test grants with isolated fixtures |
| [optimize](optimize/SKILL.md) | Measure performance and verify improvements |
| [ship](ship/SKILL.md) | Match the reviewed build to GitHub CI and hand it over |
| [publish](publish/SKILL.md) | Verify an authorized private deployment with a rollback copy |
| [resume](resume/SKILL.md) | Recover the current assignment from GitHub and local work |
| [doctor](doctor/SKILL.md) | Diagnose tooling and Studio workspace conflicts |

## A cleaner Studio home

Each game reuses two paths across branches. For Beacon Circuit, you play **Beacon Circuit - Playtest** while agents test **Beacon Circuit - QA**. Logs, screenshots and reports stay in a separate folder. The runner leaves open or edited files alone. It never clears your existing history.

## What you need

Install tools as you need them. Ask your agent to run **doctor** to check your setup.

- **Skills** use Node.js and the [Skills CLI](https://github.com/vercel-labs/skills) for installation. Independent review depends on an agent host that supports delegation or a separate reviewer.
- **Game builds** use Python 3.11+ and [Rokit](https://github.com/rojo-rbx/rokit). Python 3.10 needs tomli. Live automation uses signed-in Windows Studio, psutil and pywin32.
- **Visual comparisons** use the [Vercel](https://github.com/vercel-labs/before-and-after) image-pair CLI locally. The pinned CLI is deprecated. FFmpeg supports offline comparisons. Screenshots stay local unless you explicitly approve sharing them.
- **3D export** uses Blender 4.5 LTS. The art, animation and audio skills include hands-on guidance for production work.

Installing skills never publishes a game. [Private deployment](studio/templates/project/DEPLOY.md) is disabled by default.

Inspired by [rstack](https://github.com/michaelshimeles/rstack).
