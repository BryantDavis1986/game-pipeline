---
name: gp-build
description: Implements the approved design in the engine, writing code and scenes to match the signed-off mockups. Use when the design is approved and the game needs building, when implementing a screen or system, or when fixing defects that gp-verify reported. Do not use to decide how screens should look (use gp-design) or to score the result (use gp-verify).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "5"
  produces: production/05-build/build-notes.md
allowed-tools: Read Write Edit Bash Skill
---

# Build (stage 5 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

## Checklist

- [ ] 1. Read design.md, the mockups and plan.md
- [ ] 2. Build the content pipeline first, with tests
- [ ] 3. Implement systems in plan order
- [ ] 4. Implement screens against the mockups
- [ ] 5. Note what diverged, then hand to gp-verify

## Working against the engine

Drive the already-open editor through the Unity CLI rather than rebuilding in
batchmode. `unity command script eval` runs C# against the live editor and
`unity recompile` picks up changes, both in seconds; a batchmode cycle costs
minutes and that cost compounds across hundreds of iterations.

Load the Unity plugin's engine skills before writing engine code — `ui-ugui`
for Canvas and RectTransform work, `ui-uitk` for UXML and USS. Writing Unity UI
from memory produces deprecated APIs.

Use batchmode only when the editor is closed or for a release build.

## Building to the mockups

The mockups are the specification. Where the engine makes a mockup impractical,
that is a `gp-design` revision for the user to approve, not a decision to take
here and mention later.

Take every colour, size and spacing value from the tokens in `design.md` and
`game.json`. A value invented at build time is a defect `gp-verify` will catch
as M1.

## Layout that survives

Build for every aspect in `game.json` from the start. A UI built against one
reference resolution and matched halfway collides with itself at the other
aspect, and the portal iframe is a third shape again. Re-apply layout on
resize; do not assume the window never changes.

## Monetization

Ad and analytics calls go behind one small interface with stubs. Real SDK keys
and portal scripts are wired at `gp-ship`, not here. Check that whatever the
host page must load actually gets loaded — an SDK the game detects but nothing
ever injects is a silent zero.

## Hand off

Write `production/05-build/build-notes.md`: what was built, what diverged from
the mockups and why, what is stubbed. Then:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set build draft
```

Invoke `gp-verify`. Do not declare the UI finished yourself — that is
`gp-verify`'s job and it uses a rubric.

## Gotchas

- A long-running build may be waiting on a dialog rather than hung. Look at the
  screen before assuming.
- Deletion in connected folders is off by default, which also breaks git's own
  lock handling. Request it once rather than working around it.
