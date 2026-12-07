---
name: gp-pipeline
description: Reports where a game production stands and routes to the one stage skill that should run next. Use when the user asks what is next, to continue or resume the pipeline, for production status, or to start a new game. Do not use to carry out a stage; this skill only routes.
license: Proprietary
metadata:
  version: "0.1.0"
  role: router
allowed-tools: Read Bash(python3 *)
---

# Pipeline router

This skill decides *which* stage runs next. It never performs a stage itself.

## Current state

Run this and read the result before continuing:

```
python3 "C:/Projects/game-pipeline/scripts/state.py" next 2>&1 || echo '{"action":"no-production"}'
```

## What to do with that

Read the JSON above and take exactly one of these paths.

| `action` | Do this |
|---|---|
| `no-production` | No game is in progress here. Ask the user for a title and a slug, then run `state.py init --slug <slug> --title "<title>"` and invoke `gp-concept`. |
| `run-skill` | Invoke the skill named in `skill` and no other skill. Say which stage you are starting, in one line. |
| `await-approval` | Stop. Show the user the `tell_user` text. Do not start the next stage and do not approve anything yourself. |
| `complete` | All ten stages are approved or done. Report the state and ask whether to start the next game. |

## Why routing is centralised

The stage skills deliberately do not claim generic phrases like "continue" or
"what's next", so they don't compete with each other for a vague request. This
skill owns those phrases. If the user names a stage directly, let that stage's
own skill trigger instead.

## The ten stages

concept, business, plan, design, build, verify, balance, marketing, ship, track.

Four need the user's approval: **concept, business, design, ship**. The rest
advance on their own once their validator passes, so work continues while
nobody is watching.

## Gotchas

- If `state.py` errors about a schema version, the production folder predates
  this plugin version. Read `references/state-schema.md` in gp-conventions
  before touching `pipeline.json`.
- Never edit `production/pipeline.json` by hand. `state.py` is its only writer,
  and the gate hook trusts it.
