# game-pipeline

A Claude Code plugin that takes a game from an idea to a published, measured
product, in ten stages, with four approval gates that are enforced rather than
requested.

Built for a solo pipeline running multiple titles, where the expensive failures
are: building UI nobody looked at first, choosing a money model after choosing
platforms, and never deciding when to stop working on something.

## Install

```
/plugin marketplace add BryantDavis1986/game-pipeline
/plugin install game-pipeline@jigwright
```

## Use

```
/game-pipeline:gp-pipeline          # where am I, what runs next
/game-pipeline:gp-approve concept   # you only; Claude cannot run this
```

Start a new game from inside its repo. `gp-pipeline` initialises
`production/pipeline.json` and routes from there.

## The stages

| # | Stage | Gate | Artifact |
|---|---|---|---|
| 1 | concept | **you** | `production/01-concept/concept.md` |
| 2 | business | **you** | `production/02-business/business.md` |
| 3 | plan | — | `production/03-plan/plan.md` |
| 4 | design | **you** | `production/04-design/design.md` |
| 5 | build | — | `production/05-build/build-notes.md` |
| 6 | verify | — | `production/06-verify/verify-report.md` |
| 7 | balance | — | `production/07-balance/balance-report.md` |
| 8 | marketing | — | `production/08-marketing/marketing.md` |
| 9 | ship | **you** | `production/09-ship/ship-record.md` |
| 10 | track | — | `production/10-track/metrics.md` |

Concept and design are conversations that loop until you say they are done.
Verify loops back to build until the UI passes its rubric. Track feeds the next
game's concept.

## How the gates actually hold

Three independent layers, because prose alone does not work:

1. `gp-approve` sets `disable-model-invocation: true`, so Claude cannot invoke it.
2. `state.py approve` refuses without `--by-user`.
3. A `PreToolUse` hook denies writes into a stage folder whose gated
   predecessor is not approved, and tells Claude why.

## Layout

```
.claude-plugin/plugin.json      manifest
skills/gp-*/SKILL.md            one per stage, plus router, conventions, approve
scripts/state.py                sole writer of production/pipeline.json
scripts/gate_hook.py            PreToolUse gate
hooks/hooks.json                registers the gate
```

Per-game settings live in that game's `game.json`, never in the plugin, so the
skills are identical across every title.

## Developing

```
python3 scripts/state.py --help
claude plugin validate .
```

Bump `version` in `.claude-plugin/plugin.json` on every change; it is the cache
key, and installs do not update without it.
