---
name: gp-marketing
description: Produces the store listing, capture clips and organic launch plan for a game, writing production/08-marketing/marketing.md. Use when preparing a store page, screenshots, trailer or short-form clips, planning how players will find the game, or deciding on paid promotion. Do not use for the revenue model itself (use gp-business).
license: Proprietary
metadata:
  version: "0.1.0"
  pipeline-stage: "8"
  produces: production/08-marketing/marketing.md
allowed-tools: Read Write Edit Bash WebSearch WebFetch Skill
---

# Marketing (stage 8 of 10)

**REQUIRED BACKGROUND:** load `gp-conventions`.

## Checklist

- [ ] 1. Read business.md for platforms and audience
- [ ] 2. Write the listing
- [ ] 3. Produce the visual assets
- [ ] 4. Cut short-form clips
- [ ] 5. Write the organic plan
- [ ] 6. Decide on paid, which defaults to no

## 2. Listing

Per platform: title, short description, long description, keywords, category.
Lead with the verb — what the player does — not the genre. Check each store's
current character limits rather than assuming.

## 3. Visual assets

Icon, feature graphic, screenshots at each store's required sizes, capsule art
where needed. Pull them from the same screenshot harness `gp-verify` uses, so
the store images are the real game at the real resolutions.

The icon is judged at thumbnail size against every other icon on the page.
Rubric check J4 applies here more than anywhere.

## 4. Clips

Record gameplay with Unity Recorder or a scripted play session, then cut 9:16
clips. The test is the muted three-second rule: with no sound and no context,
does the clip show something happening that a viewer wants to see again? If
the concept's twist is not visible in three seconds, say so — that is a
finding about the game, not about the edit.

## 5. Organic plan

Where the audience already is, what gets posted, and at what cadence. For web
portals, the thing that actually drives reach is the portal's own featuring,
which is decided on first-session retention and load time — so the strongest
marketing action is usually fixing those, and that belongs in the plan.

Note which platforms pay more for traffic you bring yourself, because that
changes where a link is worth posting.

## 6. Paid

**Default: no paid user acquisition.** Only consider it if `game.json` sets
`"paid_ua": true`. If it does, write the budget, the channel, the target cost
per install and the threshold at which it stops — never an open-ended spend.

If the revenue model only works with paid traffic, that is a stage 2 finding
that was missed; say so rather than quietly proposing a budget.

```
python3 "C:/Projects/game-pipeline/scripts/state.py" set marketing draft
```

Then invoke `gp-ship`.

## Gotchas

- Do not put a real person's photo in a store asset.
- Stores increasingly require disclosure of AI-generated content in the game or
  its marketing. `production/LICENSES.md` is where that answer comes from.
