# game-pipeline

A Claude Code plugin that takes a game from an idea to a published, measured
product in ten stages, with four points where a human signs off.

Built for a solo pipeline running several titles, where the expensive failures
are building UI nobody looked at first, choosing a money model after choosing
platforms, and never deciding when to stop working on something.

## Install

```
/plugin marketplace add BryantDavis1986/game-pipeline
/plugin install game-pipeline@jigwright
```

The repo is its own marketplace, so no separate catalog is needed.

## Use

From inside a game's repository:

```
/game-pipeline:gp-pipeline
```

It reports where the production stands and runs the stage that comes next.
On a fresh repo it asks for a title and a slug, creates `production/`, and
starts the concept stage.

You do not type commands to approve. When a gated stage is ready, Claude shows
you the artifact and asks with a question you answer by choosing. If you prefer
typing, `/game-pipeline:gp-approve <stage>` is there, and Claude cannot run it.

## The stages

| # | Stage | Signed off by | Artifact |
|---|---|---|---|
| 1 | concept | **you** | `production/01-concept/concept.md` |
| 2 | business | **you** | `production/02-business/business.md` |
| 3 | plan | pipeline | `production/03-plan/plan.md` |
| 4 | design | **you** | `production/04-design/design.md` |
| 5 | build | pipeline | `production/05-build/build-notes.md` |
| 6 | verify | pipeline | `production/06-verify/verify-report.md` |
| 7 | balance | pipeline | `production/07-balance/balance-report.md` |
| 8 | marketing | pipeline | `production/08-marketing/marketing.md` |
| 9 | ship | **you** | `production/09-ship/ship-record.md` |
| 10 | track | pipeline | `production/10-track/metrics.md` |

Concept and design are conversations that loop until you say they are done.
Verify loops back to build until the UI passes its rubric. Track feeds the next
game's concept.

## How the state works

`state.py` is the only writer of `production/pipeline.json`. `init` copies the
script into the game repo at `production/_pipeline/state.py`, so every later
call uses a path relative to the repo root — no environment variable, no plugin
path, and the script always sits on the same filesystem as the state it
manages. That last point matters when the agent reaches the repo through a
remote shell.

```
cd <game repo>
python3 production/_pipeline/state.py status
python3 production/_pipeline/state.py guard <stage>     # may I write here?
python3 production/_pipeline/state.py next              # what runs next
```

A stage opens when the stage before it is settled — `approved` by a human for a
gated stage, `done` by the pipeline for an automatic one. Approval stores a
SHA-256 digest of the artifact and how the approval was obtained. Edit an
approved artifact afterwards and the pipeline notices the digest no longer
matches and stops until you approve it again.

## What enforces what

Stated plainly, because it differs by where the plugin runs.

| Mechanism | Where it works | What it stops |
|---|---|---|
| `gp-approve` is `disable-model-invocation` | everywhere | Claude invoking the approval skill |
| `approve` needs `--by-user` | everywhere | an approval recorded without the claim being explicit |
| Digest check on every read path | everywhere | advancing past an artifact edited after sign-off |
| `guard` | everywhere, when called | writing into a stage that is not open |
| PreToolUse hook | where the hook runs and the repo is local | file-path writes, and shell redirects it recognises |

The hook cannot see a write made through an interpreter, and sees nothing when
the repo is on a different machine from the agent. In an agent session with
shell access, **no mechanism makes skipping a stage impossible.** What this
provides is a correct path one command long and a record that makes a deviation
visible afterwards. That is worth knowing rather than assuming otherwise.

## Layout

```
.claude-plugin/plugin.json      manifest and marketplace
skills/gp-*/SKILL.md            router, conventions, ten stages, approval
scripts/state.py                the state machine; self-installs per game
scripts/gate_hook.py            PreToolUse gate
hooks/hooks.json                registers the gate
```

Per-game settings live in that game's own `game.json`, never in the plugin, so
the skills are identical across every title.

## Developing

```
python3 scripts/state.py --help
claude plugin validate .
```

Bump `version` in `.claude-plugin/plugin.json` on every change; it is the cache
key and installs do not update without it.
