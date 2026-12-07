---
name: gp-track
description: Reads a released game's metrics, judges them against the kill switch set in the business model, and recommends killing, iterating or scaling, writing production/10-track/metrics.md. Use when live analytics or revenue numbers come in, when asked how a shipped game is performing, or when deciding whether to keep working on it. Do not use to forecast revenue before launch (use gp-business) or to tune difficulty (use gp-balance).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "10"
  produces: production/10-track/metrics.md
allowed-tools: Read Write Edit Bash WebSearch Skill
---

# Track (stage 10 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

With ten titles running, this is the stage that decides where effort goes. Its
job is as much to stop work as to continue it.

## Checklist

- [ ] 1. Pull the numbers
- [ ] 2. Compare to the kill switch
- [ ] 3. Give one verdict
- [ ] 4. Record and feed forward

## 1. Numbers

From the analytics and ad dashboards and whatever the store reports: installs
or plays, first-session completion, retention, session length, revenue per
user, and the funnel through the early content. Where a connector exists for
the service, use it rather than reading dashboards by hand.

Include the drop-off point: the content index where most players stop. It is
usually the most actionable number available and it is usually earlier than
expected. Features gated behind content most players never reach are features
built for nobody.

## 2. Against the kill switch

`production/02-business/business.md` set thresholds before launch, precisely so
this judgement is not made emotionally with the work already sunk. Compare
each one. State which were met and which were not.

## 3. One verdict

**Kill**, **iterate** or **scale**. Pick one and say the single strongest
reason. Sunk cost is not a criterion; if the user seems attached, say so
plainly.

- Kill: record what was learned and stop.
- Iterate: name the one change with the most leverage, and re-enter at the
  stage that owns it.
- Scale: name what to do more of.

## 4. Feed forward

What this game taught that changes how the next one is made goes somewhere the
next production will actually read — a note in the pipeline repo, not just this
report. That is the only mechanism by which ten games get better rather than
being ten independent attempts.

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set track draft
```

## Gotchas

- Judge a portal's limited-traffic test window on its own terms; its numbers
  are not comparable to full release.
- Low retention on a game nobody finished loading is a load-time problem, not a
  design problem. Check the technical funnel before concluding anything about
  the game.
