#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Maintainer helper for pull requests from forks (docs/external-contributions.md#5-for-maintainers-processing-an-external-pull-request).

  python -I tools/external_pr.py held                                  # open pull requests with runs awaiting approval
  python -I tools/external_pr.py status N                              # head, files, runs per context, confirmation
  python -I tools/external_pr.py approve-runs N --head SHA [--allow-sensitive]
  python -I tools/external_pr.py confirm N --head SHA --message TEXT   # review on SHA + label
  python -I tools/external_pr.py rerun-stale N --head SHA              # re-run gate runs that predate the confirmation
  python -I tools/external_pr.py notify [--dry-run]                    # scheduled workflow: one notice per held head

Uses the GitHub CLI (`gh`) with the caller's credentials. Every write names the head commit the maintainer
checked and stops if the pull request has moved on. The tool never merges, never approves a run of a pull
request that changes .github/, tools/, REUSE.toml or LICENSES/ unless told to, and never uses an administrator bypass. The `notify`
command only reads run metadata and writes a fixed comment; it never checks out or runs code of a pull request.
"""
import argparse
import json
import os
import subprocess
import sys

# GITHUB_REPOSITORY counts only inside GitHub Actions: a stale variable in a maintainer's shell must not
# point the write commands at another repository.
REPO = (os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("GITHUB_REPOSITORY")) or "MPEGGroup/Scene-Description"
GATE = "PR quality gate"
CONFIRM = "human-approval:confirmed"
SENSITIVE = (".github/", "tools/", "REUSE.toml", "LICENSES/")
STALE = {"failure", "cancelled", "timed_out", "startup_failure"}
BOT = "github-actions[bot]"  # author of the notices (GITHUB_TOKEN)
MAX_NOTICES = 5  # notices per run of `notify`
MAX_FILES = 3000  # GitHub lists at most this many files of a pull request
NOTICE_MARK = "<!-- external-pr:held-runs {sha} -->"
NOTICE = (NOTICE_MARK + "\n"
          "Thank you for the contribution. The checks of this pull request are waiting for a maintainer to approve "
          "them: GitHub holds workflow runs from a first-time contributor's fork until then. This is expected and "
          "needs nothing from you; this comment lets the maintainers know. What happens next: "
          "https://github.com/MPEGGroup/Scene-Description/blob/main/docs/external-contributions.md")


def gh(*args, data=None):
    r = subprocess.run(["gh", *args], input=data, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()[:300]}")
    return r.stdout


def api(path, *args, data=None):
    out = gh("api", *args, path, data=data)
    return json.loads(out) if out.strip() else None


def pages(path):
    out = gh("api", "--paginate", "--slurp", path)
    return [x for page in json.loads(out) for x in (page if isinstance(page, list) else page.get("workflow_runs", []))]


# ---------------------------------------------------------------- decisions (pure; unit-tested)

def sensitive(files):
    return sorted(f for f in files if f.startswith(SENSITIVE))


def held_runs(runs, head):
    """Runs on `head` that wait for a maintainer's approval; only 'pull_request' runs can be approved by API."""
    held = [r for r in runs if r.get("head_sha") == head and r.get("conclusion") == "action_required"]
    return ([r for r in held if r.get("event") == "pull_request"], [r for r in held if r.get("event") != "pull_request"])


def latest_per_context(runs, head, name=GATE):
    """The latest run of the gate per event context on `head` (GitHub keeps one result per context)."""
    latest = {}
    for r in sorted((r for r in runs if r.get("head_sha") == head and r.get("name") == name),
                    key=lambda r: (r.get("created_at") or "", r.get("id") or 0)):
        latest[r.get("event")] = r
    return latest


def stale_gate_runs(runs, head):
    """Latest gate runs on `head` that ended red and were not held: candidates for a re-run after confirmation."""
    return [r for r in latest_per_context(runs, head).values()
            if r.get("status") == "completed" and r.get("conclusion") in STALE]


def confirmation_body(message):
    text = (message or "").strip()
    if not text or CONFIRM in text:
        raise SystemExit("--message: describe what you checked; the confirmation line is added by the tool")
    # The gate ignores the confirmation line inside a code block or an HTML comment; an unclosed one in the message
    # would hide the line, and the new review would replace the approver's earlier confirmation.
    if any(m in text for m in ("```", "~~~", "<!--", "-->")):
        raise SystemExit("--message: no code fences or HTML comments (they would hide the confirmation line)")
    return f"{text}\n\n{CONFIRM}\n"


def needs_notice(comments, head):
    """True unless the bot already posted the notice for this head (other people's comments do not count)."""
    mark = NOTICE_MARK.format(sha=head)
    return not any(mark in (c.get("body") or "") and (c.get("user") or {}).get("login") == BOT for c in comments)


def same_source(run, p):
    """The run belongs to pull request `p`: same head commit and head branch, and the pull request's head repository.
    GitHub reports 'pull_request_review' runs with the base repository as head repository, also for forks."""
    head = p["head"]
    repo = ((run.get("head_repository") or {}).get("full_name") or "").lower()
    allowed = {((head.get("repo") or {}).get("full_name") or "").lower()} - {""}
    if run.get("event") == "pull_request_review":
        allowed.add(REPO.lower())
    return run.get("head_sha") == head["sha"] and run.get("head_branch") == head.get("ref") and repo in allowed


def files_complete(p, files):
    """The file list is the whole change (GitHub stops listing at 3000 files)."""
    return len(files) == p.get("changed_files") and len(files) < MAX_FILES


# ---------------------------------------------------------------- GitHub reads

def pr(n):
    """The pull request and its changed files, read for one head (stops if the head moves during the read)."""
    p = api(f"repos/{REPO}/pulls/{int(n)}")
    files = [f["filename"] for f in pages(f"repos/{REPO}/pulls/{int(n)}/files?per_page=100")]
    again = api(f"repos/{REPO}/pulls/{int(n)}")
    if again["head"]["sha"] != p["head"]["sha"]:
        raise SystemExit("the pull request head changed while it was read: run the command again")
    return p, files


def open_pulls():
    return pages(f"repos/{REPO}/pulls?state=open&per_page=100")


def held_by_pr(runs, pulls):
    """{(pull request number, head SHA): [held runs]}. Runs from forks do not list their pull request (`pull_requests`
    is empty), so a run is matched by head commit, head repository and head branch."""
    out = {}
    for r in runs:
        if r.get("conclusion") != "action_required":
            continue
        for p in pulls:
            if same_source(r, p):
                out.setdefault((p["number"], p["head"]["sha"]), []).append(r)
    return out


def runs_for(p):
    """The runs of pull request `p` on its head."""
    runs = pages(f"repos/{REPO}/actions/runs?head_sha={p['head']['sha']}&per_page=100")
    return [r for r in runs if same_source(r, p)]


def require_head(p, head):
    if not head or len(head) != 40 or p["head"]["sha"] != head:
        raise SystemExit(f"the pull request head is {p['head']['sha']}, not {head!r}: check the new head first "
                         "(give the full 40-character SHA)")


# ---------------------------------------------------------------- commands

def cmd_held(_a):
    runs = pages(f"repos/{REPO}/actions/runs?status=action_required&per_page=100")
    by_head = held_by_pr(runs, open_pulls())
    if not by_head:
        print("no open pull request has runs awaiting approval")
    for (n, head), rs in sorted(by_head.items()):
        print(f"PR #{n} head {head[:12]}: " + ", ".join(f"{r['name']} ({r['event']}, run {r['id']})" for r in rs))
    return 0


def cmd_status(a):
    p, files = pr(a.number)
    head = p["head"]["sha"]
    runs = runs_for(p)
    state = "merged" if p.get("merged_at") else p.get("state")
    print(f"PR #{a.number} by {p['user']['login']} ({'fork' if p['head']['repo'] and p['head']['repo']['fork'] else 'branch'}; {state})")
    print(f"head {head}; mergeable_state {p.get('mergeable_state')}; labels {[x['name'] for x in p['labels']]}")
    print(f"{len(files)} changed file(s){'' if files_complete(p, files) else ' (INCOMPLETE list)'}; "
          f"sensitive: {sensitive(files) or 'none'}")
    approvable, other = held_runs(runs, head)
    for r in approvable + other:
        print(f"  held: {r['name']} ({r['event']}, run {r['id']}){'' if r in approvable else ' - not approvable by API'}")
    for ev, r in latest_per_context(runs, head).items():
        print(f"  gate [{ev}]: {r['status']}/{r.get('conclusion')} (run {r['id']}, attempt {r.get('run_attempt')})")
    reviews = pages(f"repos/{REPO}/pulls/{int(a.number)}/reviews?per_page=100")
    bound = [r for r in reviews if r.get("commit_id") == head and CONFIRM in (r.get("body") or "")]
    print(f"  review on this head with the confirmation line: "
          f"{'by ' + ', '.join(r['user']['login'] for r in bound) if bound else 'none'} (the gate decides whether it binds)")
    return 0


def cmd_approve_runs(a):
    p, files = pr(a.number)
    require_head(p, a.head)
    if not files_complete(p, files):
        raise SystemExit(f"GitHub listed {len(files)} of {p.get('changed_files')} changed files: the change cannot be "
                         "checked for sensitive paths here; review it in a clone and approve the runs on GitHub")
    s = sensitive(files)
    if s and not a.allow_sensitive:
        raise SystemExit(f"the pull request changes {', '.join(s[:5])}: security review first, then --allow-sensitive")
    approvable, other = held_runs(runs_for(p), a.head)
    for r in approvable:
        gh("api", "-X", "POST", f"repos/{REPO}/actions/runs/{r['id']}/approve")
        print(f"approved {r['name']} ({r['event']}, run {r['id']})")
    for r in other:
        print(f"not approvable by API (does not block the merge): {r['name']} ({r['event']}, run {r['id']})")
    if not approvable:
        print("no approvable runs on this head")
    return 0


def cmd_confirm(a):
    p, _files = pr(a.number)
    require_head(p, a.head)
    body = confirmation_body(a.message)
    r = api(f"repos/{REPO}/pulls/{int(a.number)}/reviews", "-X", "POST", "--input", "-",
            data=json.dumps({"commit_id": a.head, "event": "COMMENT", "body": body}))
    print(f"review {r['id']} on {r['commit_id']} ({r['state']})")
    if CONFIRM not in [x["name"] for x in p["labels"]]:
        gh("pr", "edit", str(int(a.number)), "-R", REPO, "--add-label", CONFIRM)
        print(f"label {CONFIRM} added")
    print("next: approve held runs of a first-time contributor (approve-runs), wait for the runs, then rerun-stale")
    return 0


def cmd_rerun_stale(a):
    p, _files = pr(a.number)
    require_head(p, a.head)
    stale = stale_gate_runs(runs_for(p), a.head)
    for r in stale:
        gh("run", "rerun", str(r["id"]), "-R", REPO)
        print(f"re-running {r['name']} ({r['event']}, run {r['id']}, was {r['conclusion']})")
    if not stale:
        print("no stale gate run on this head")
    return 0


def cmd_notify(a):
    """Post one notice per held head of an open pull request (scheduled workflow; trusted context only)."""
    runs = pages(f"repos/{REPO}/actions/runs?status=action_required&per_page=100")
    posted, errors = 0, []
    for n, head in sorted(held_by_pr(runs, open_pulls())):
        if posted >= MAX_NOTICES:
            print(f"limit of {MAX_NOTICES} notices per run reached; the rest follow in the next run")
            break
        try:  # one pull request that cannot be commented on (for example a locked conversation) stops nothing
            comments = pages(f"repos/{REPO}/issues/{int(n)}/comments?per_page=100")
            if not needs_notice(comments, head):
                continue
            if a.dry_run:
                print(f"would notify PR #{n} (head {head[:12]})")
            else:
                api(f"repos/{REPO}/issues/{int(n)}/comments", "-X", "POST", "--input", "-",
                    data=json.dumps({"body": NOTICE.format(sha=head)}))
                print(f"notified PR #{n} (head {head[:12]})")
            posted += 1
        except (SystemExit, ValueError, KeyError, TypeError) as e:
            errors.append(f"PR #{n}: {e}")
    for e in errors:
        print(f"error: {e}")
    return 1 if errors else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("held")
    s = sub.add_parser("status")
    s.add_argument("number", type=int)
    for name in ("approve-runs", "confirm", "rerun-stale"):
        s = sub.add_parser(name)
        s.add_argument("number", type=int)
        s.add_argument("--head", required=True, help="full SHA of the head you checked")
        if name == "approve-runs":
            s.add_argument("--allow-sensitive", action="store_true")
        if name == "confirm":
            s.add_argument("--message", required=True)
    s = sub.add_parser("notify")
    s.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    return {"held": cmd_held, "status": cmd_status, "approve-runs": cmd_approve_runs, "confirm": cmd_confirm,
            "rerun-stale": cmd_rerun_stale, "notify": cmd_notify}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
