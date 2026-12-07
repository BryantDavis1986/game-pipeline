#!/usr/bin/env python3
"""PreToolUse gate: refuse writes into a stage whose predecessor is unapproved.

An instruction in a skill is a request; this is enforcement. It covers two
shapes of tool call:

  * tools that declare a file path (Write, Edit, NotebookEdit)
  * shell tools, by reading the command string for a redirect or a path into a
    stage folder

The second is deliberately crude. A heredoc piped through an interpreter can
slip past it, which is why `state.py guard` exists as the documented check and
why the conventions file says plainly what this hook does and does not stop.

Fails open on anything it cannot parse, so it never blocks ordinary work.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from state import STAGES, STATE, drifted, settled
except Exception:
    print(json.dumps({}))
    sys.exit(0)

STAGE_RE = re.compile(r"production/(\d{2})-[a-z]+/")

ALLOW = {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                "permissionDecision": "allow"}}


def deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def targets(payload):
    """Stage indices this call looks like it will write to."""
    ti = payload.get("tool_input") or {}
    found = set()

    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if path:
        m = STAGE_RE.search(path.replace("\\", "/"))
        if m:
            found.add(int(m.group(1)))
        return found

    cmd = ti.get("command") or ""
    if not cmd:
        return found
    norm = cmd.replace("\\", "/")
    # Only flag a stage path that appears with something write-shaped near it.
    for m in STAGE_RE.finditer(norm):
        window = norm[max(0, m.start() - 90):m.end() + 90]
        if re.search(r"(>|>>|tee\b|cp\b|mv\b|install\b|rsync\b|dd\b|"
                     r"\bopen\s*\(|write_text|writelines|Set-Content|Out-File)", window):
            found.add(int(m.group(1)))
    return found


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        print(json.dumps(ALLOW)); return

    idxs = targets(payload)
    if not idxs or not os.path.exists(STATE):
        print(json.dumps(ALLOW)); return
    try:
        with open(STATE, encoding="utf-8") as f:
            s = json.load(f)
    except Exception:
        print(json.dumps(ALLOW)); return

    for index in sorted(idxs):
        if index <= 1 or index > len(STAGES):
            continue
        prev_name = STAGES[index - 2][0]
        prev = (s.get("stages") or {}).get(prev_name) or {}
        if not settled(prev):
            how = ("Show the user %s and ask whether to approve it."
                   % prev.get("artifact", "the previous artifact")
                   if prev.get("gate") else
                   "Finish %s first." % prev_name)
            print(json.dumps(deny(
                "Stage %d follows '%s', which is '%s'. Writing there would skip "
                "it. %s" % (index, prev_name,
                            prev.get("status", "not-started"), how))))
            return
        if drifted(prev):
            print(json.dumps(deny(
                "Stage %d is gated on '%s', which was signed off but has changed "
                "since. %s no longer matches the digest recorded at approval. Ask "
                "the user to review it and approve it again."
                % (index, prev_name, prev.get("artifact", "its artifact")))))
            return

    print(json.dumps(ALLOW))


if __name__ == "__main__":
    main()
