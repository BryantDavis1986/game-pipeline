---
name: gp-pipeline
description: Reports where a game production stands and routes to the one stage skill that should run next, and puts a gated stage to the user for approval. Use when the user asks what is next, to continue or resume the pipeline, for production status, to approve a stage, or to start a new game. Do not use to carry out a stage; this skill only routes.
license: Proprietary
metadata:
  version: "0.2.0"
  role: router
allowed-tools: Read Write Bash AskUserQuestion Skill
---

# Pipeline router

Decides *which* stage runs next, and handles approvals. Never performs a stage.

## Before anything: find the state

Every command runs **from the game repository's root**, and no working
directory survives between tool calls, so each call starts with `cd`.

```
cd <game repo> && python3 production/_pipeline/state.py next
```

If `production/_pipeline/state.py` is missing, this repo has no production yet.
Bootstrap it once — see **Starting a new game** below.

## Keeping a game's copy current

Each game carries the `state.py` it was initialised with, so a plugin update
does not reach it. `next` reports the game's `script_version`. If the plugin's
copy is newer, upgrade that game once:

```
cd <game repo> && python3 production/_pipeline/state.py upgrade --from <plugin>/scripts/state.py
```

The installed plugin's folder may carry a suffix such as `game-pipeline~g2`
after an update, so match on the directory name rather than assuming it.

## What to do with the result

Read the JSON and take exactly one path.

| `action` | Do this |
|---|---|
| `run-skill` | Invoke the skill named in `skill`, and no other. Say which stage you are starting, in one line. |
| `ask-approval` | Put it to the user. See **Approvals** below. Do not start the next stage. |
| `await-approval` | Same, but the artifact changed after it was signed off. Say so, then ask again. |
| `complete` | All ten stages are settled. Report and ask whether to start the next game. |

If the script reports no state file, see **Starting a new game**.

## Approvals

Four stages need the user: **concept, business, design, ship**.

When a stage is waiting, **ask with a question the user can answer by
choosing**, not by typing a command. Use the session's question tool with
options along the lines of *Approve* and *Request changes*, after telling them
in two or three lines what the artifact says and what is still open in it.

Record only what they actually chose:

```
cd <game repo> && python3 production/_pipeline/state.py approve <stage> --by-user --via dialog
```

If they ask for changes, revise the artifact and ask again.

**Never record an approval the user did not give.** Not from "ok", not from
"continue", not from them failing to object. The state stores *how* the
approval was obtained, so a reader can tell a click from a guess. If you are
reasoning about whether something counted as approval, it did not.

A user may instead run the `gp-approve` skill themselves. That skill is
deliberately out of your reach.

## Starting a new game

Ask for a title and a slug, then run `init` once from the plugin's copy of the
script, which installs a copy into the repo:

```
cd <game repo> && python3 <plugin>/scripts/state.py init --slug <slug> --title "<Title>"
```

Find `<plugin>` by looking, in order, for a readable `scripts/state.py` under:
`$CLAUDE_PLUGIN_ROOT`, then `~/.claude/plugins/synced/*/game-pipeline`, then
`~/.claude/plugins/*/game-pipeline`.

**If the shell that can reach the game repo cannot read any of those** — which
happens when the repo is on a different machine from the plugin — read the
script from wherever you *can* read it and write it to
`<game repo>/production/_pipeline/state.py` yourself, then run `init` from
there. It is a single dependency-free file. This is a one-time copy per game.

Then invoke `gp-concept`.

## Why routing is centralised

Stage skills deliberately do not claim phrases like "continue" or "what's
next", so they never compete for a vague request. This skill owns them. If the
user names a stage, let that stage's own skill trigger instead.

## Gotchas

- Never edit `production/pipeline.json` by hand. `state.py` is its only writer
  and the gate reads it.
- A schema-version error means the production predates this plugin version.
  Read `references/state-schema.md` in `gp-conventions` first.
