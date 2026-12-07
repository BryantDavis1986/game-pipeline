---
name: gp-conventions
description: Shared file layout, state rules and house standards for the game production pipeline. Loaded as required background by the stage skills; not useful on its own.
license: Proprietary
metadata:
  version: "0.1.0"
  role: background
user-invocable: false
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

## Running the script

Every call is made **from the game repository's root**, and no working
directory survives between tool calls, so each one starts with `cd`:

```
cd <game repo> && python3 production/_pipeline/state.py status
```

`init` installs that copy into the repo, so it always sits on the same
filesystem as the state it manages and needs no environment variable. After
bootstrap, never reach for a plugin path again.

## Rules that hold at every stage

1. **Read inputs from disk, never from memory of the conversation.** Stages run
   days apart and in different sessions. If you need the concept, open
   `production/01-concept/concept.md`.
2. **`state.py` is the only writer of `pipeline.json`.** The gate reads that
   file, so hand-editing it breaks the gates silently.
3. **Check before writing a stage artifact:**
   `cd <repo> && python3 production/_pipeline/state.py guard <stage>` exits
   non-zero and says why when the stage is closed.
4. **Never record an approval the user did not give.** Ask with a question they
   answer by choosing, then record what they chose. Not "ok", not "continue",
   not silence. Set `awaiting-approval` and stop.
5. **Keep headings exactly as the templates give them.** Later stages parse them.
6. **One artifact per stage.** Write nothing outside your own stage folder.
7. **Record every asset's provenance** in `production/LICENSES.md`: source,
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

## What actually enforces the gates

The honest answer differs by surface, so it is written down rather than assumed.

| Mechanism | Where it works | What it stops |
|---|---|---|
| `gp-approve` is `disable-model-invocation` | everywhere the plugin loads | Claude invoking the approval skill at all |
| `approve` needs `--by-user` | everywhere | an approval recorded without the claim being explicit |
| `approved_by` records dialog or command | everywhere | nothing alone; it makes the claim auditable |
| Digest check on every read path | everywhere | advancing past an artifact edited after sign-off |
| `guard` | everywhere, when called | writing into a closed stage |
| PreToolUse hook | where the hook runs and the repo is local | file-path writes, and shell redirects it recognises |

The hook cannot see a write made through an interpreter, and sees nothing at
all when the repo is on a different machine from the agent. So in a session
with shell access **no mechanism makes skipping a gate impossible**. What this
pipeline provides is a correct path one command long, and a record that makes a
deviation visible afterwards.

Trusting a hook that may not be running is worse than knowing it isn't.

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
