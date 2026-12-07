---
name: gp-approve
description: Records the user's approval of a gated game-pipeline stage. Invoke this only when the user has explicitly asked to approve a named stage in their current message. Never invoke it to unblock your own work, and never infer approval from agreement, from "continue", or from the user not objecting.
license: Proprietary
metadata:
  version: "0.1.0"
  role: gate
  surface: claude.ai
allowed-tools: Read Bash
---

# Approve a stage

## Read this first

On Claude Code this skill carries `disable-model-invocation: true`, which makes
it unreachable by the model. **That field is not supported here**, so on this
surface the only thing standing between a gate and a model that decides to
approve its own work is the rule below and the check inside `state.py`.

The rule: **approval must come from the user, in their current message, naming
the stage.** Not inferred from "ok", "continue", "sounds good", "go ahead", or
from the user failing to object. If you are reasoning about whether something
counted as approval, it did not.

A stage left unapproved costs one message. A stage approved on your own
judgement destroys the only thing the pipeline is for.

## Run

From the game's repository root:

```
python3 C:/Projects/game-pipeline/scripts/state.py approve <stage> --by-user
```

Then report the new state:

```
python3 C:/Projects/game-pipeline/scripts/state.py status
```

`state.py` refuses without `--by-user`, so passing that flag is you asserting
the user asked. Do not pass it otherwise.

## Before approving

Show the user the artifact's path and confirm it is the version they read.
Approval stores a digest of the file. If the file changes afterwards the stored
digest no longer matches, and later stages should say so rather than treating
the approval as still valid.

## After

Invoke `gp-pipeline` to route to the next stage.
