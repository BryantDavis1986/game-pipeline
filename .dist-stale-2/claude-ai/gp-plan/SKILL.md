---
name: gp-plan
description: Breaks an approved concept and business model into a screen inventory, system list and ordered task plan under production/03-plan/. Use when the question is what screens the game needs, what to build in what order, or how the content pipeline works. Do not use to decide the visual look (use gp-design).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "3"
  produces: production/03-plan/plan.md
allowed-tools: Read Write Edit Bash(python3 *) TaskCreate TaskUpdate
---

# Plan (stage 3 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

## State

Run this and read the result before continuing:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" status --stage 3 2>&1
```

## Checklist

- [ ] 1. Read concept.md and business.md
- [ ] 2. Enumerate every screen
- [ ] 3. List the systems
- [ ] 4. Specify the content pipeline
- [ ] 5. Set the balance targets
- [ ] 6. Write the task list
- [ ] 7. Write plan.md and hand off

## 2. Screens

`production/03-plan/screens.md`, one entry per screen: name, purpose, what the
player can do there, what it needs from other systems, and which of them is
the first thing a new player sees.

**Count non-gameplay screens as screens.** Menu, settings, level select,
results, failure, store, onboarding. A previous title's worst UI was on the
menu, and the menu was never listed anywhere.

This file is the contract `gp-design` mocks and `gp-verify` scores. A screen
missing here gets improvised in the engine.

## 3. Systems

One line of purpose each, in build order. A system goes in only if the concept
or the business model needs it; everything else is scope. Note explicitly what
is *not* being built, because an agent adds what it is not told to skip.

## 4. Content pipeline

Build this first and as a separate tool: a generator, a validator that proves
each piece of content is correct, a difficulty metric, and an export format.
Acceptance is "generates N pieces, all validated, difficulty rising across
them". Hand-made content inside the game build does not scale to ten titles.

## 5. Balance targets

Numbers `gp-balance` will check: session length, difficulty curve shape,
failure rate per attempt, time-to-first-win, economy rates if any.

## 6. Tasks

Create the task list with dependencies. Milestones end in something a person
can check, never "polish".

## 7. Write and hand off

`production/03-plan/plan.md` with `##` headings: Screens · Systems · Not
building · Content pipeline · Balance targets · Milestones. Then:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set plan draft
```

Invoke `gp-design` and no other skill. This stage is not gated; it advances on
its own.

## Gotchas

- Monetization placements are screens too. Where the rewarded prompt appears is
  a design decision, not something to improvise at build time.
