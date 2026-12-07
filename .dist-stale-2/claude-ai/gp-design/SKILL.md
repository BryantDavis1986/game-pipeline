---
name: gp-design
description: Turns an approved plan into an agreed visual design — tokens, a mockup of every screen, concept art and any 3D assets — under production/04-design/. Use when the user wants to design screens, see mockups, pick an art direction, review or revise the look, or generate game art. Do not use to implement the design in the engine (use gp-build).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "4"
  consumes: production/03-plan/screens.md
  produces: production/04-design/design.md
allowed-tools: Read Write Edit Bash(python3 *) WebSearch Skill
---

# Design (stage 4 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

**This stage is a loop and it is the one that gets skipped.** The temptation is
to write a token file and start building. Don't: a bad screen caught here costs
a regenerate, and caught after implementation costs a rebuild. Every screen in
`screens.md` gets a mockup the user has actually looked at.

## State

Run this and read the result before continuing:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" status --stage 4 2>&1
```

## Checklist

- [ ] 1. Read plan/screens.md and business.md
- [ ] 2. Agree a direction before drawing everything
- [ ] 3. Write the tokens
- [ ] 4. Mock every screen at every target aspect
- [ ] 5. Produce art and 3D assets, with provenance
- [ ] 6. Loop until the user approves the look
- [ ] 7. Write design.md, set awaiting-approval, stop

## 2. Direction first

Show two or three directions as a single screen each, not the whole set. Cheap
to throw away. Get one chosen before drawing twelve screens in a style the user
dislikes.

Load the `frontend-design` skill if installed — its guidance on avoiding
generic defaults applies directly. For engine-specific UI construction, the
Unity plugin's `ui-ugui` and `ui-uitk` skills are the current APIs; working
from memory produces deprecated calls.

## 3. Tokens

Palette, type scale, spacing grid, corner radii, component set. Write them to
`design.md` and into `game.json` so the build reads the same numbers. Every
later colour or size comes from here, not from a fresh decision.

## 4. Mock every screen

For each screen in `screens.md`, produce a static mockup at each aspect the
game targets — at minimum portrait phone and desktop landscape, plus a
portal-iframe shape for web. Save to `production/04-design/mockups/`.

Check each against the same rubric `gp-verify` will enforce later, so the
mockup cannot pass a standard the build is then held to:
`C:/Projects/game-pipeline/skills/gp-verify/references/ui-rubric.md`.

A mockup that fails the rubric is not a design decision to defend; it is a
mockup to fix.

## 5. Art and 3D

Concept art, icons, UI parts and any 3D models belong here, not mid-build.
For 3D, the Meshy skills handle generation, rigging and export if installed.

Two rules, both from `gp-conventions`:
- Nothing generated on a free tier ships. Free tiers commonly keep ownership,
  publish your outputs, or forbid commercial use.
- Every asset gets a row in `production/LICENSES.md` as it is created, not at
  the end. Source, licence, date, tool and plan tier.

Programmatic assets — SVG icons, nine-slice frames, palette recolours — are
fully owned, need no licence review and keep ten games visually consistent.
Prefer them where they work.

## 6. The loop

Present, take feedback, revise. The user's comments on a design are direction
for the next round, never approval to build. Keep going until they say the
screens, art and models are agreed.

## 7. Write and stop

`production/04-design/design.md` with `##` headings: Direction · Tokens ·
Screens · Components · Assets · Open questions. Then:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set design awaiting-approval
```

## Handoff

After approval, invoke `gp-build` and no other skill.

## Gotchas

- A screen missing from the mockup set is a screen that will be improvised in
  the engine. Count them against `screens.md` before asking for approval.
- Menus and non-gameplay screens count. The clutter that sank a previous title
  was on the menu, not the board.
