---
name: gp-business
description: Decides how a game earns and which stores it can therefore ship to, writing production/02-business/business.md. Use when an approved concept exists and the question is monetization, pricing, ads, in-app purchases, revenue modelling, store choice or the kill-switch thresholds. Do not use for marketing or launch promotion (use gp-marketing).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "2"
  consumes: production/01-concept/concept.md
  produces: production/02-business/business.md
allowed-tools: Read Write Edit Bash(python3 *) WebSearch WebFetch
---

# Business model (stage 2 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

This stage comes before planning for one reason: **the money model decides
which stores are available, and the wrong order is expensive.** Ads were built
into a previous title while Steam was still on the target list; Steam bans
ad-based business models outright, so that work was wasted.

## State

Run this and read the result before continuing:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" status --stage 2 2>&1
```

If the previous stage is not `approved`, stop and say so.

## Checklist

- [ ] 1. Read concept.md
- [ ] 2. Pick the model
- [ ] 3. Derive the platform list from it, not the other way round
- [ ] 4. Build the revenue model with sourced figures
- [ ] 5. Carry the kill switch forward
- [ ] 6. Write, set awaiting-approval, stop

## 2. The model

One of: **premium** (paid up front), **ads** (rewarded plus interstitial),
**in-app purchases**, or a stated hybrid. Pick one as primary. Write down what
it costs the player experience, because every model costs something.

## 3. Platforms follow the model

Check each store's current rules rather than assuming — they change. The
constraint that has already bitten us: Steam's advertising policy prohibits
advertising as a business model and prohibits rewarding players for watching
ads, so an ads-funded game cannot ship there without a different desktop model.

Web portals and mobile stores have their own requirements: SDK integration,
build-size ceilings, exclusivity terms and revenue splits. Verify the current
numbers and cite them with a date. A split you remember is a split that has
probably changed.

Write the platform list as a consequence of the model, and say explicitly which
platforms the model rules out.

## 4. Revenue model

Build it from figures you looked up, each with its source and date:
reach per platform, session and retention assumptions, and the rate the model
earns at. Mark anything you calculated rather than found as an estimate.

State what "worth continuing" means as a number. A game with no stated
threshold cannot be killed, and with ten titles the ability to stop working on
seven of them is the whole point.

## 5. Kill switch

Copy the thresholds from the concept's evaluation forward, and add the revenue
threshold from step 4. Stage 10 measures against exactly this list.

## 6. Write and stop

Write `production/02-business/business.md` with `##` headings: Model ·
Platforms · Ruled out · Revenue model · Assumptions · Kill switch. Then:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set business awaiting-approval
```

Ask the user to review and run `/game-pipeline:gp-approve business`.

## Handoff

After approval, invoke `gp-plan` and no other skill.

## Gotchas

- `game.json` must end up agreeing with this document: `monetization` and
  `platforms` are read by later stages and by the build.
- Paid user acquisition stays off unless `game.json` sets `"paid_ua": true`.
  If the revenue model only works with paid traffic, say so plainly here rather
  than assuming the budget exists.
