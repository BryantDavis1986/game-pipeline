#!/usr/bin/env python3
"""PreToolUse gate: refuse writes into a stage folder whose predecessor is unapproved.

An instruction in a skill is a request; this is the enforcement. Without it a
model that decides skipping ahead is reasonable simply skips ahead.

Reads the hook payload on stdin, emits a permissionDecision on stdout.
Fails open on anything it does not understand, so a malformed payload or a
repo with no production/ folder never blocks ordinary work.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from state import STAGES, STATE, drifted
except Exception:
    print(json.dumps({}))
    sys.exit(0)

ALLOW = {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                "permissionDecision": "allow"}}


def deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps(ALLOW)); return

    path = (payload.get("tool_input") or {}).get("file_path") or ""
    norm = path.replace("\\", "/")
    m = re.search(r"production/(\d{2})-([a-z]+)/", norm)
    if not m:
        print(json.dumps(ALLOW)); return

    index = int(m.group(1))
    if index <= 1 or index > len(STAGES):
        print(json.dumps(ALLOW)); return

    if not os.path.exists(STATE):
        print(json.dumps(ALLOW)); return
    try:
        with open(STATE, encoding="utf-8") as f:
            s = json.load(f)
    except Exception:
        print(json.dumps(ALLOW)); return

    prev_name = STAGES[index - 2][0]
    prev = (s.get("stages") or {}).get(prev_name) or {}
    # Only gated stages block the next one. Automatic stages advance on their own.
    if not prev.get("gate"):
        print(json.dumps(ALLOW)); return
    if prev.get("status") == "approved":
        # An artifact edited after approval is no longer the thing the user
        # signed off on, so the gate closes again until they re-approve.
        if drifted(prev):
            print(json.dumps(deny(
                "Stage %d is gated on '%s', which was approved but has changed "
                "since. %s no longer matches the digest recorded at approval. "
                "Ask the user to review it and re-approve."
                % (index, prev_name, prev.get("artifact", "its artifact")))))
            return
        print(json.dumps(ALLOW)); return

    print(json.dumps(deny(
        "Stage %d is gated on '%s', which is '%s'. Writing %s would skip an approval "
        "the user has not given. Ask the user to review %s and run "
        "/game-pipeline:gp-approve %s."
        % (index, prev_name, prev.get("status", "not-started"), norm,
           prev.get("artifact", "the previous artifact"), prev_name))))


if __name__ == "__main__":
    main()
