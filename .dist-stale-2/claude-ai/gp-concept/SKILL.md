---
name: gp-concept
description: Develops a game idea into a finished concept document at production/01-concept/concept.md through repeated discussion with the user. Use when starting a new game, exploring or narrowing ideas, picking what to build next, or revising a concept after feedback. Do not use to decide how the game earns money (use gp-business) or to list screens and tasks (use gp-plan).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "1"
  produces: production/01-concept/concept.md
allowed-tools: Read Write Edit Bash(python3 *) WebSearch WebFetch Skill
---

# Concept (stage 1 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions` before writing anything.

**This stage is a conversation, not a document generator.** It ends when the
user says the concept is complete, not when you have filled in the template.
Expect several rounds.

## State

Run this and read the result before continuing:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" status --stage 1 2>&1 || echo "no production yet"
```

## Checklist (copy into your response and tick off)

- [ ] 1. Market pass — what is actually rising right now
- [ ] 2. Precedent pass — what has been tried and what it cost
- [ ] 3. Put 3 candidates in front of the user
- [ ] 4. Loop on the chosen one until the user calls it done
- [ ] 5. Write concept.md, set awaiting-approval, stop

## 1. Market pass

Use the `scanning-game-trends` skill if it is installed, otherwise search
directly. You need: which mechanics are rising, which are saturated, and
title-level evidence rather than genre totals. Never state a market number from
memory — it goes stale and it is the one kind of error that invalidates
everything downstream.

## 2. Precedent pass

If the GameGene connector is available, use it. It holds sourced records of
what real studios decided and what they traded away:

- `gamegene_genes` — does this mechanic have a lineage? Where did it come from,
  and what did later games change? Keeps us from reinventing or cloning.
- `gamegene_joseki` — the recurring design judgements, such as how much to show
  before the player commits, and never letting a loss feel unfair.
- `gamegene_claims` — one game's specific decision, its aim and its cost.

Never put the user's unreleased game content or playtest reactions into a
search query or an `intent` field. GameGene's own guidance asks for this.

Report precedent separately from your own reading of it. The records are
evidence; the conclusion is yours and should be labelled as yours.

## 3. Three candidates

Use `brainstorming-game-ideas` if installed. Present exactly three, different
from each other in mechanic or risk, not three reskins. For each: the core loop
in one sentence, the twist a muted three-second clip could show, how content
gets made, and what would kill it.

Then run the chosen one through `evaluating-game-ideas` for a GO / PIVOT / KILL
and its kill-switch thresholds. Those thresholds get carried into stage 2 and
cashed in stage 10 — write them down even when the verdict is GO.

## 4. The loop

Keep going until the user says it is complete. The concept is done when all of
these have an answer they are happy with, not when you have written something
in each heading:

core loop · the fantasy · what the first minute teaches · progression ·
win and lose conditions · failure framing · content plan and how it scales ·
session length · scope ceiling · why now · what would kill it

When the user pushes back, change the concept — do not defend the draft. Their
comments are direction for the next round, not approval of this one.

## 5. Write and stop

Write `production/01-concept/concept.md` with one `##` heading per item above,
spelled exactly as listed. Then:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set concept awaiting-approval
```

Tell the user to review it and run `/game-pipeline:gp-approve concept`.
Do not approve it yourself and do not start stage 2.

## Handoff

Once the user has approved, invoke `gp-business` and no other skill.

## Gotchas

- If concept.md already exists, this is a revision. Diff against it, keep what
  the user liked, and say what changed.
- A GO verdict with no kill switch is not finished. Stage 10 has nothing to
  measure against.
