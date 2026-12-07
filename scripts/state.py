#!/usr/bin/env python3
"""Single writer for production/pipeline.json.

Every stage reads its inputs from disk rather than from conversation, because a
loaded skill only survives compaction as its first 5000 tokens and a forked
subagent never sees the chat at all. This file is the one place stage status is
written, so the gate hook and the router always agree on where a game is.

Usage:
  state.py init  --slug pixel-proof --title "Pixel Proof"
  state.py status [--stage N]
  state.py set <stage> <draft|awaiting-approval>
  state.py approve <stage>          # refuses unless called with --by-user
  state.py next
"""
import argparse, datetime, hashlib, json, os, sys

SCHEMA_VERSION = 1

STAGES = [
    ("concept",   "01-concept",   "concept.md"),
    ("business",  "02-business",  "business.md"),
    ("plan",      "03-plan",      "plan.md"),
    ("design",    "04-design",    "design.md"),
    ("build",     "05-build",     "build-notes.md"),
    ("verify",    "06-verify",    "verify-report.md"),
    ("balance",   "07-balance",   "balance-report.md"),
    ("marketing", "08-marketing", "marketing.md"),
    ("ship",      "09-ship",      "ship-record.md"),
    ("track",     "10-track",     "metrics.md"),
]

# Stages a human must approve. Everything else advances on its own once its
# validator passes, so the pipeline keeps moving while nobody is watching.
GATES = {"concept", "business", "design", "ship"}

STATUSES = ("not-started", "draft", "awaiting-approval", "approved")
ROOT = "production"
STATE = os.path.join(ROOT, "pipeline.json")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def load():
    if not os.path.exists(STATE):
        _die("no %s. Run: state.py init --slug <slug> --title <title>" % STATE, 2)
    with open(STATE, encoding="utf-8") as f:
        s = json.load(f)
    if s.get("schema_version") != SCHEMA_VERSION:
        _die("pipeline.json is schema v%s, this script is v%s. Migrate before continuing."
             % (s.get("schema_version"), SCHEMA_VERSION))
    return s


def save(s):
    os.makedirs(ROOT, exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(s, f, indent=2)
        f.write("\n")
    os.replace(tmp, STATE)


def digest(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def drifted(st):
    """True when an approved artifact no longer matches the digest stored at
    approval. Recording a digest and never checking it is the same as not
    having one, so every read path below calls this."""
    if st.get("status") != "approved" or not st.get("approved_digest"):
        return False
    return digest(st["artifact"]) != st["approved_digest"]


def stage_index(name):
    for i, (n, _, _) in enumerate(STAGES, start=1):
        if n == name or str(i) == str(name):
            return i
    _die("unknown stage %r. Stages: %s" % (name, ", ".join(n for n, _, _ in STAGES)))


def cmd_init(a):
    if os.path.exists(STATE):
        _die("%s already exists; refusing to overwrite a production in progress." % STATE)
    s = {
        "schema_version": SCHEMA_VERSION,
        "slug": a.slug,
        "title": a.title,
        "created_at": _now(),
        "stages": {},
    }
    for i, (name, folder, artifact) in enumerate(STAGES, start=1):
        os.makedirs(os.path.join(ROOT, folder), exist_ok=True)
        s["stages"][name] = {
            "index": i,
            "status": "not-started",
            "gate": name in GATES,
            "artifact": "%s/%s/%s" % (ROOT, folder, artifact),
            "approved_at": None,
            "approved_digest": None,
        }
    save(s)
    print("initialised %s for %s" % (STATE, a.slug))


def cmd_status(a):
    s = load()
    if a.stage:
        i = stage_index(a.stage)
        name = STAGES[i - 1][0]
        st = s["stages"][name]
        prev = STAGES[i - 2][0] if i > 1 else None
        prev_st = s["stages"][prev] if prev else None
        prev_drift = drifted(prev_st) if prev_st else False
        out = {
            "stage": name, "index": i, "status": st["status"],
            "artifact": st["artifact"],
            "drifted": drifted(st),
            "previous_stage": prev,
            "previous_status": prev_st["status"] if prev_st else None,
            "unblocked": (prev is None
                          or (prev_st["status"] == "approved" and not prev_drift)),
        }
        if prev_drift:
            out["blocked_reason"] = (
                "%s was approved, but %s has changed since. Re-approve it."
                % (prev, prev_st["artifact"]))
        print(json.dumps(out, indent=2))
        return
    print("%s  (%s)" % (s["title"], s["slug"]))
    for name, _, _ in STAGES:
        st = s["stages"][name]
        mark = "*" if st["gate"] else " "
        note = "  <- CHANGED SINCE APPROVAL, re-approve" if drifted(st) else ""
        print("  %2d%s %-10s %s%s" % (st["index"], mark, name, st["status"], note))
    print("  (* = needs your approval)")


def cmd_set(a):
    if a.status not in ("draft", "awaiting-approval"):
        _die("set only accepts draft or awaiting-approval. Approval is a separate command.")
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    if i > 1:
        prev = STAGES[i - 2][0]
        if s["stages"][prev]["status"] != "approved" and s["stages"][prev]["gate"]:
            _die("stage %d (%s) is gated on %s, which is %s."
                 % (i, name, prev, s["stages"][prev]["status"]))
    s["stages"][name]["status"] = a.status
    save(s)
    print("%s -> %s" % (name, a.status))


def cmd_approve(a):
    # The approving skill sets disable-model-invocation, so the model cannot
    # reach this path on its own. The flag makes that explicit in the data too.
    if not a.by_user:
        _die("approval is user-only. This must come from the gp-approve skill, "
             "which only a human can invoke.", 3)
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    st = s["stages"][name]
    if not os.path.exists(st["artifact"]):
        _die("cannot approve %s: %s does not exist." % (name, st["artifact"]))
    st["status"] = "approved"
    st["approved_at"] = _now()
    st["approved_digest"] = digest(st["artifact"])
    save(s)
    print("%s approved (%s)" % (name, st["approved_digest"]))


def cmd_next(a):
    s = load()
    for name, _, _ in STAGES:
        st = s["stages"][name]
        if st["status"] == "approved":
            if drifted(st):
                print(json.dumps({
                    "action": "await-approval", "stage": name,
                    "artifact": st["artifact"],
                    "tell_user": "%s changed after you approved it. Review %s and "
                                 "re-approve before the pipeline continues."
                                 % (name, st["artifact"])}, indent=2))
                return
            continue
        if st["status"] == "awaiting-approval":
            print(json.dumps({"action": "await-approval", "stage": name,
                              "artifact": st["artifact"],
                              "tell_user": "Review %s, then run /game-pipeline:gp-approve %s"
                                           % (st["artifact"], name)}, indent=2))
            return
        print(json.dumps({"action": "run-skill", "stage": name,
                          "skill": "gp-" + name, "status": st["status"]}, indent=2))
        return
    print(json.dumps({"action": "complete", "stage": None}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("init");    q.add_argument("--slug", required=True); q.add_argument("--title", required=True); q.set_defaults(fn=cmd_init)
    q = sub.add_parser("status");  q.add_argument("--stage"); q.set_defaults(fn=cmd_status)
    q = sub.add_parser("set");     q.add_argument("stage"); q.add_argument("status"); q.set_defaults(fn=cmd_set)
    q = sub.add_parser("approve"); q.add_argument("stage"); q.add_argument("--by-user", action="store_true"); q.set_defaults(fn=cmd_approve)
    q = sub.add_parser("next");    q.set_defaults(fn=cmd_next)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
