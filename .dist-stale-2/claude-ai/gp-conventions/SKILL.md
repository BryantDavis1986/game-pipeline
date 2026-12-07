---
name: gp-conventions
description: Shared file layout, state rules and house standards for the game production pipeline. Loaded as required background by the stage skills; not useful on its own.
license: Proprietary
metadata:
  version: "0.1.0"
  role: background
---

# Pipeline conventions

Every stage skill loads this instead of repeating it. One copy, so it cannot drift.

## Where things live

```
<game-repo>/
  production/
    pipeline.json          state; state.py is its only writer
    01-concept/concept.md
    02-business/business.md
    03-plan/plan.md  screens.md  tasks.md
    04-design/design.md  mockups/  art/
    05-build/build-notes.md
    06-verify/verify-report.md  shots/
    07-balance/balance-report.md
    08-marketing/marketing.md  assets/
    09-ship/ship-record.md
    10-track/metrics.md
  game.json                per-title config: ids, palette, targets
```

## Rules that hold at every stage

1. **Read inputs from disk, never from memory of the conversation.** Stages run
   days apart and in different sessions. If you need the concept, open
   `production/01-concept/concept.md`.
2. **`state.py` is the only writer of `pipeline.json`.** A hook reads that file
   to decide whether a write is allowed, so hand-editing it breaks the gates
   silently.
3. **Never mark a stage approved.** Approval is user-only: it must come from
   the user's current message, naming the stage. On Claude Code a frontmatter
   flag makes `gp-approve` unreachable by the model and a hook blocks writes
   into a stage whose predecessor is unapproved. **Neither exists on
   claude.ai**, so on this surface the rule is the enforcement. Set
   `awaiting-approval` and stop.
4. **Keep headings exactly as the templates give them.** Later stages parse them.
5. **One artifact per stage.** Write nothing outside your own stage folder.
6. **Record every asset's provenance** in `production/LICENSES.md`: source,
   licence, date, and the tool and plan tier if it was generated. Portals make
   the developer attest they own the rights, and a paid-tier generation with an
   ownership clause is only defensible if you can show which tier produced it.

## Per-title config

`game.json` holds everything that differs between games, so the skills
themselves never change:

```json
{
  "slug": "pixel-proof",
  "title": "Pixel Proof",
  "engine": "unity",
  "unity_version": "6000.3.27f1",
  "platforms": ["webgl", "android"],
  "monetization": "ads",
  "orientation": "both",
  "palette": { "bg": "#11131C", "accent": "#5AC8E3" },
  "ad_ids": { "admob_app": "", "admob_rewarded": "", "admob_interstitial": "" },
  "portals": { "crazygames": "", "poki": "", "itch": "" }
}
```

## House standards

- Unity work goes through the Unity CLI against the already-open editor, not
  batchmode rebuilds, unless the editor is closed. Batchmode costs minutes per
  iteration; `unity command script eval` costs seconds.
- No paid user acquisition unless `game.json` sets `"paid_ua": true`. The
  default is organic only.
- Generated art is never shipped from a free tier. Free tiers commonly retain
  ownership, make outputs public, or forbid commercial use.

## Reference files

- `references/state-schema.md` — read only when `state.py` reports a schema
  error or you are migrating an old production folder.
