---
name: gp-balance
description: Checks a game's difficulty curve, pacing and economy against the targets set in the plan by simulating them, writing production/07-balance/balance-report.md. Use when tuning difficulty, checking whether progression ramps correctly, or deciding whether a failure rule is too harsh. Do not use for visual checks (use gp-verify).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "7"
  produces: production/07-balance/balance-report.md
allowed-tools: Read Write Edit Bash Skill
---

# Balance (stage 7 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

Balance is measured by running the content, not by playing a level and forming
an impression.

## Checklist

- [ ] 1. Read the balance targets in plan.md
- [ ] 2. Run every piece of content through the validator
- [ ] 3. Plot the curve and compare to target
- [ ] 4. Check the failure rules against precedent
- [ ] 5. Report, and fix or escalate

## 2. Run the content

The content pipeline built in stage 5 has a validator and a difficulty metric.
Run all of it. Report: how many pieces pass, the difficulty score of each, and
any that are unsolvable, trivial or duplicated.

## 3. The curve

Difficulty across the content in play order should rise monotonically, or
rise with deliberate dips if the plan says so. Flag every reversal and every
jump larger than the plan allows. A curve that spikes at piece 7 loses players
at piece 7.

Also check: time-to-first-win, and the fraction of content reachable before
the first failure.

## 4. Failure rules

How a loss feels is a design decision with recorded precedent, not a number to
pick. If GameGene is available, `gamegene_joseki` holds the recurring judgement
that a loss must not feel unfair, with the games that follow it and the games
that deliberately break it; `gamegene_struggles` takes a symptom such as
players quitting after a loss and returns what other studios did about it.

A hard mistake cap is the usual suspect. Check it against precedent before
defending it.

Keep unreleased content and playtest reactions out of search queries.

## 5. Report

`production/07-balance/balance-report.md`: the target, the measured value, pass
or fail, and the change if it failed. Include the curve as data, not prose.

Apply fixes that are parameter changes. Anything needing a rule change goes
back to the user as a design question, because it changes the concept they
approved.

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set balance draft
```

Then invoke `gp-marketing`.

## Gotchas

- Generated content that validates can still be dull. Sample a few by hand and
  say whether the solve path is interesting, separately from the metric.
- Difficulty measured by the solver is difficulty for a perfect player. Note
  where a human would find it harder.
