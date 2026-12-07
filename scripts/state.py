#!/usr/bin/env python3
"""Pipeline state for one game. Single writer of production/pipeline.json.

Portable by design: `init` copies this script into the game's own repository at
production/_pipeline/state.py, so from then on every call uses a path relative
to the repo root and no environment variable, plugin root or absolute path is
involved. The script always sits on the same filesystem as the state it manages,
which matters when the agent driving it reaches the repo through a remote shell.

Run every command from the game repository's root:

  python3 production/_pipeline/state.py status

Bootstrap, once per game, from wherever the plugin's copy is readable:

  python3 <plugin>/scripts/state.py init --slug my-game --title "My Game"
"""
import argparse, datetime, hashlib, json, os, shutil, sys

SCHEMA_VERSION = 1
SCRIPT_VERSION = "0.2.0"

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

# Stages a human must sign off. Everything else finishes itself with `complete`,
# so the pipeline keeps moving while nobody is watching.
GATES = {"concept", "business", "design", "ship"}

ROOT = "production"
STATE = os.path.join(ROOT, "pipeline.json")
LOCAL = os.path.join(ROOT, "_pipeline", "state.py")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def load():
    if not os.path.exists(STATE):
        _die("no %s here. Run this from the game repository's root, or run "
             "`init` first." % STATE, 2)
    with open(STATE, encoding="utf-8") as f:
        s = json.load(f)
    if s.get("schema_version") != SCHEMA_VERSION:
        _die("pipeline.json is schema v%s, this script is v%s. Migrate first."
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


def settled(st):
    """A stage the pipeline may advance past."""
    return st.get("status") in ("approved", "done")


def drifted(st):
    """An artifact edited after it was signed off is no longer the thing that
    was signed off, so recording a digest and never checking it is the same as
    not having one. Every read path calls this."""
    if not settled(st) or not st.get("approved_digest"):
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
        "script_version": SCRIPT_VERSION,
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
            "approved_by": None,
            "approved_digest": None,
        }
    save(s)

    # Self-install, so later calls need no plugin root and no absolute path.
    os.makedirs(os.path.dirname(LOCAL), exist_ok=True)
    me = os.path.abspath(__file__)
    if os.path.abspath(LOCAL) != me:
        shutil.copyfile(me, LOCAL)
    print("initialised %s for %s" % (STATE, a.slug))
    print("installed %s (v%s) — use that path from now on" % (LOCAL, SCRIPT_VERSION))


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
            "artifact": st["artifact"], "gate": st["gate"],
            "drifted": drifted(st),
            "previous_stage": prev,
            "previous_status": prev_st["status"] if prev_st else None,
            "unblocked": prev is None or (settled(prev_st) and not prev_drift),
        }
        if prev_drift:
            out["blocked_reason"] = ("%s was signed off, but %s has changed since. "
                                     "Re-approve it." % (prev, prev_st["artifact"]))
        print(json.dumps(out, indent=2))
        return
    print("%s  (%s)" % (s["title"], s["slug"]))
    for name, _, _ in STAGES:
        st = s["stages"][name]
        mark = "*" if st["gate"] else " "
        note = "  <- CHANGED SINCE APPROVAL, re-approve" if drifted(st) else ""
        by = ""
        if st["status"] == "approved" and st.get("approved_by"):
            by = " (via %s)" % st["approved_by"]
        print("  %2d%s %-10s %s%s%s" % (st["index"], mark, name, st["status"], by, note))
    print("  (* = needs the user's approval)")


def cmd_set(a):
    if a.status not in ("draft", "awaiting-approval"):
        _die("set accepts draft or awaiting-approval. Finishing a stage is "
             "`approve` (gated) or `complete` (automatic).")
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    if i > 1:
        prev = STAGES[i - 2][0]
        if not settled(s["stages"][prev]) and s["stages"][prev]["gate"]:
            _die("stage %d (%s) is gated on %s, which is %s."
                 % (i, name, prev, s["stages"][prev]["status"]))
    s["stages"][name]["status"] = a.status
    save(s)
    print("%s -> %s" % (name, a.status))


def cmd_approve(a):
    """Record a human's approval of a gated stage.

    `--via` is how the approval was obtained and is stored in the state, so a
    reader can tell an approval the user clicked from one typed at a prompt.
    Nothing here can prove a dialog was shown; what it does is make the claim
    explicit and auditable rather than implicit.
    """
    if not a.by_user:
        _die("approval is user-only. It must come from the user's own decision "
             "— a dialog they answered, or a command they ran.", 3)
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    st = s["stages"][name]
    if not st["gate"]:
        _die("%s is an automatic stage. Use `complete`." % name, 3)
    if not os.path.exists(st["artifact"]):
        _die("cannot approve %s: %s does not exist." % (name, st["artifact"]))
    st["status"] = "approved"
    st["approved_at"] = _now()
    st["approved_by"] = a.via
    st["approved_digest"] = digest(st["artifact"])
    save(s)
    print("%s approved via %s (%s)" % (name, a.via, st["approved_digest"]))


def cmd_complete(a):
    """Finish an automatic stage. Refuses on a gated one, so it can never
    become a side door around an approval."""
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    st = s["stages"][name]
    if st["gate"]:
        _die("%s is gated: it needs the user's approval, not complete." % name, 3)
    if not os.path.exists(st["artifact"]):
        _die("cannot complete %s: %s does not exist." % (name, st["artifact"]))
    st["status"] = "done"
    st["approved_at"] = _now()
    st["approved_by"] = "auto"
    st["approved_digest"] = digest(st["artifact"])
    save(s)
    print("%s done (%s)" % (name, st["approved_digest"]))


def cmd_guard(a):
    """Is writing into this stage allowed right now? Exits non-zero when not.

    The documented check before writing a stage artifact. A hook covers tools
    that declare a file path; this covers everything else, including shell
    redirection and scripts, on any surface.
    """
    s = load()
    i = stage_index(a.stage)
    name = STAGES[i - 1][0]
    if i > 1:
        prev_name = STAGES[i - 2][0]
        prev = s["stages"][prev_name]
        # Order is the rule: stage N opens when stage N-1 is settled. Whether a
        # human or the pipeline settled it only changes who closes it.
        if not settled(prev):
            how = ("ask the user to review %s and approve it" % prev["artifact"]
                   if prev["gate"] else
                   "finish %s first (`complete %s`)" % (prev_name, prev_name))
            _die("blocked: stage %d (%s) follows %s, which is %s. %s."
                 % (i, name, prev_name, prev["status"], how), 4)
        if drifted(prev):
            _die("blocked: %s was signed off but %s has changed since. Ask the "
                 "user to review it and approve it again."
                 % (prev_name, prev["artifact"]), 4)
    print("ok: %s is open for writing (%s)" % (name, s["stages"][name]["artifact"]))


def cmd_upgrade(a):
    """Replace this game's copy of the script with a newer one.

    A game carries a snapshot of state.py taken at init, so a plugin update
    never reaches it on its own. This is the one command that closes that gap,
    and `next` reports when it is needed."""
    src = os.path.abspath(a.src)
    if not os.path.exists(src):
        _die("no script at %s" % src)
    s = load()
    shutil.copyfile(src, LOCAL)
    was = s.get("script_version")
    # Read the incoming version out of the file we just installed.
    ver = "unknown"
    with open(LOCAL, encoding="utf-8") as f:
        for line in f:
            if line.startswith("SCRIPT_VERSION"):
                ver = line.split('"')[1]; break
    s["script_version"] = ver
    save(s)
    print("upgraded %s: %s -> %s" % (LOCAL, was, ver))


def cmd_next(a):
    s = load()
    for name, _, _ in STAGES:
        st = s["stages"][name]
        if settled(st):
            if drifted(st):
                print(json.dumps({
                    "action": "await-approval", "stage": name,
                    "artifact": st["artifact"],
                    "script_version": SCRIPT_VERSION,
                    "tell_user": "%s changed after it was signed off. Ask the user "
                                 "to review %s and approve it again."
                                 % (name, st["artifact"])}, indent=2))
                return
            continue
        if st["status"] == "awaiting-approval":
            print(json.dumps({
                "action": "ask-approval", "stage": name, "gate": st["gate"],
                "script_version": SCRIPT_VERSION,
                "artifact": st["artifact"],
                "tell_user": "Ask the user to approve %s. Show them %s, put the "
                             "decision to them as a question with Approve and "
                             "Request changes, and record only what they choose."
                             % (name, st["artifact"])}, indent=2))
            return
        print(json.dumps({"action": "run-skill", "stage": name,
                          "skill": "gp-" + name, "status": st["status"],
                          "script_version": SCRIPT_VERSION}, indent=2))
        return
    print(json.dumps({"action": "complete", "stage": None,
                      "script_version": SCRIPT_VERSION}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=SCRIPT_VERSION)
    sub = p.add_subparsers(dest="cmd", required=True)

    q = sub.add_parser("init");     q.add_argument("--slug", required=True); q.add_argument("--title", required=True); q.set_defaults(fn=cmd_init)
    q = sub.add_parser("status");   q.add_argument("--stage"); q.set_defaults(fn=cmd_status)
    q = sub.add_parser("set");      q.add_argument("stage"); q.add_argument("status"); q.set_defaults(fn=cmd_set)
    q = sub.add_parser("approve");  q.add_argument("stage"); q.add_argument("--by-user", action="store_true"); q.add_argument("--via", choices=("dialog", "command"), default="dialog"); q.set_defaults(fn=cmd_approve)
    q = sub.add_parser("complete"); q.add_argument("stage"); q.set_defaults(fn=cmd_complete)
    q = sub.add_parser("guard");    q.add_argument("stage"); q.set_defaults(fn=cmd_guard)
    q = sub.add_parser("upgrade");  q.add_argument("--from", dest="src", required=True); q.set_defaults(fn=cmd_upgrade)
    q = sub.add_parser("next");     q.set_defaults(fn=cmd_next)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
