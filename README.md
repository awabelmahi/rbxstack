# rbxstack

Build a Roblox game from a playable starter, give agents focused production skills, and require evidence before shipping. Inspired by [rstack](https://github.com/michaelshimeles/rstack). These workflows are written for Roblox. No external AI review service is required.

## First game

Clone this private repo with an authenticated GitHub account. Use Python 3.10+ and [Rokit](https://github.com/rojo-rbx/rokit). From PowerShell in the checkout:

```powershell
$env:RBXSTACK_HOME = (Get-Location).Path
python rbxstack.py list
python rbxstack.py new ../BeaconDemo --name "Beacon Demo"
Set-Location ../BeaconDemo
rokit install
python scripts/check.py
python "$env:RBXSTACK_HOME/tools/studio/run.py" preview build/game.rbxl
```

The starter is an ordered checkpoint game. Step on 2 first and confirm it is ignored. Complete 1, 2, 3 for a lap. See the [starter guide](templates/project/README.md). Creating a folder makes no Git, GitHub or Roblox changes outside that folder.

## Install skills

From the toolkit root, choose an agent's skill directory. This example scopes the install to one project.

```powershell
python rbxstack.py install ../BeaconDemo/.agents/skills
python rbxstack.py doctor
```

Append names such as `review studio` for a subset. Existing skill names stop installation. Keep the checkout available at RBXSTACK_HOME for tools. For a host without SKILL.md discovery, point the agent at the relevant files below. Native delegation and automatic skill routing depend on the host. The installer copies instructions, never edits host settings and never starts background agents. Pin a toolkit commit for repeatable projects.

## Pick a workflow

| Intent | Skills |
|---|---|
| Set up or recover | [new-game](new-game/SKILL.md), [doctor](doctor/SKILL.md), [resume](resume/SKILL.md) |
| Build a feature | [new-feature](new-feature/SKILL.md), [orchestrate](orchestrate/SKILL.md), [code-structure](code-structure/SKILL.md) |
| Produce art and sound | [blender](blender/SKILL.md), [assets](assets/SKILL.md), [animation](animation/SKILL.md), [audio](audio/SKILL.md) |
| Shape the player experience | [roblox-ui](roblox-ui/SKILL.md), [monetization](monetization/SKILL.md), [unslop](unslop/SKILL.md), [optimize](optimize/SKILL.md) |
| Prove the change | [studio](studio/SKILL.md), [before-and-after](before-and-after/SKILL.md), [evidence-driven-testing](evidence-driven-testing/SKILL.md) |
| Review and deliver | [review](review/SKILL.md), [ship](ship/SKILL.md), [publish](publish/SKILL.md) |

Ask the lead to “Use new-feature to add a fastest lap timer, verify two players independently, and get independent review.” Agree on the issue, test the baseline, isolate work, build, replay the same scenario and have a fresh agent review the exact commit. The lead resolves findings and obtains a new pass after any change. GitHub Issues owns progress.

Run `python <toolkit>/rbxstack.py review <external-record.json> --author <agent-id>` in the clean game checkout. The [review record](review/SKILL.md) checks the SHA, decision, distinct names and passing evidence fields. It cannot authenticate a reviewer or determine whether evidence is truthful. The lead checks that independently. CI does not start a model or enforce branch protection.

## What runs locally

- Windows Studio automation requires signed-in Studio and pywin32. Use `python -m pip install pywin32` in your chosen Python environment. Automated sessions use an exclusive lock and disposable process tree. Personal previews stay open. No memory polling. Screenshot collection is best effort and fails the evidence gate if requested frames are missing.
- FFmpeg and ffprobe compare equally sized captures. Blender 4.5 LTS exports static GLB files, review renders and geometry reports. See [the sample command](blender/SKILL.md). Rigging, animation, audio production, UI and economy work are guided procedures, not automatic generators.
- The [starter workflows](templates/project/.github/workflows) check pull requests, create downloadable builds, prepare draft releases and support explicitly enabled private delivery. Follow [private deployment setup](templates/project/DEPLOY.md) before enabling anything. No key is needed to build or test.
- Run `python -m unittest discover -s tests -v` here. Deployment tests use a simulated transport. Hosted Studio play, device performance and live commerce require separate evidence.
