---
name: gp-approve
description: Records the user's approval of a gated pipeline stage. Only a human can run this.
license: Proprietary
metadata:
  version: "0.1.0"
  role: gate
disable-model-invocation: true
argument-hint: "<stage>  e.g. concept, business, design, ship"
allowed-tools: Read Bash(python3 *)
---

# Approve a stage

This skill carries `disable-model-invocation: true`, so Claude cannot run it.
That is the point: it is the mechanism that makes a gate real rather than a
promise. `state.py approve` also refuses without `--by-user`, so the gate holds
even if the frontmatter is edited away.

## Run

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" approve $1 --by-user
```

Then report the new state:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" status
```

## Before approving

Show the user the artifact's path and confirm it is the version they reviewed.
Approval stores a digest of the file; if it changes afterwards, the approval no
longer matches and later stages should say so rather than proceeding quietly.

## After

Invoke `gp-pipeline` to route to the next stage.
