---
name: gp-approve
description: Records your approval of a gated pipeline stage. Only you can run this; Claude normally asks you with a dialog instead.
license: Proprietary
metadata:
  version: "0.2.0"
  role: gate
disable-model-invocation: true
argument-hint: "<stage>  e.g. concept, business, design, ship"
allowed-tools: Read Bash
---

# Approve a stage

You do not normally need this. When a gated stage is ready, Claude asks you
with a question you answer by choosing, and records what you chose. This skill
is the typed alternative, and it carries `disable-model-invocation: true` so
Claude cannot invoke it at all.

## Run

From the game repository's root:

```
python3 production/_pipeline/state.py approve $1 --by-user --via command
```

Then show the new state:

```
python3 production/_pipeline/state.py status
```

## Before approving

Confirm the artifact on disk is the version you read. Approval stores a digest
of the file; if it changes afterwards the pipeline notices and stops until you
approve it again.

## After

Invoke `gp-pipeline` to route to the next stage.
