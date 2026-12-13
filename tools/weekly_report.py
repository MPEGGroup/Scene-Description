#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Weekly operational report (Markdown) from the public register.

  python -I tools/weekly_report.py [--khronos FILE] [--today YYYY-MM-DD] [--since-days 7] [--out FILE]

Sections: lifecycle overview, ready for a human decision, blocked, deadlines
(overdue and due), Khronos drift (from tools/khronos_monitor.py --json output),
register changes in the period (git log), and the recurring meeting duties.
Read-only. The report is uploaded as a workflow artifact; it is not posted.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deadlines  # noqa: E402
import lifecycle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def register_log(root, days):
    try:
        out = subprocess.run(["git", "-C", str(root), "log", f"--since={days} days ago", "--format=%h %ad %s",
                              "--date=short", "--", "registry/"], capture_output=True, text=True, check=True).stdout
        return [x for x in out.splitlines() if x]
    except (OSError, subprocess.CalledProcessError):
        return []


def build(root, today, khronos_rows=None, days=7):
    doc = lifecycle.load(root / "registry/extensions.yaml")
    model = lifecycle.Model(lifecycle.load(root / "registry/lifecycle.yaml"))
    ms = lifecycle.load(root / "registry/milestones.yaml")
    meeting = deadlines.current_meeting(ms, today)
    rows = lifecycle.status_rows(doc, model)
    names = {e["id"]: e["name"] for e in doc["extensions"]}
    out = [f"# Weekly operational report ({today.isoformat()})", "",
           "Generated from the public register (proposed procedures). Read-only; no action was taken by automation.", "",
           "## Lifecycle overview", "", "| Stage | Entries |", "|---|---|"]
    for s, n in sorted(Counter(r["stage"] for r in rows).items(), key=lambda x: model.all_stage_ids().index(x[0])):
        out.append(f"| {s} | {n} |")
    out += ["", "| Readiness | Entries |", "|---|---|"]
    for s, n in sorted(Counter(r["readiness"] for r in rows).items()):
        out.append(f"| {s} | {n} |")
    ready = [r for r in rows if r["readiness"] == "ready"]
    out += ["", "## Ready for a human decision", ""]
    out += [f"- {names[r['id']]} -> {r['next_stage']}: " + "; ".join(g["text"] for g in r["gaps"]) for r in ready] or ["- none"]
    out += ["", "## Blocked", ""]
    blocked = [e for e in doc["extensions"] if e["lifecycle"].get("blocked")]
    out += [f"- {e['name']} ({e['lifecycle']['blocked']['reason_class']}): " + "; ".join(e["lifecycle"]["blocked"]["refs"])
            for e in blocked] or ["- none"]
    dl = [r for r in deadlines.report(doc, ms, meeting, today) if r["status"] in ("overdue", "due", "unknown")]
    out += ["", f"## Deadlines (current MPEG meeting: {meeting or 'unknown'})", ""]
    out += [f"- {r['identifier']}: {r['title']} - {r['due_date'] or ('MPEG#' + str(r['due_meeting']) if r['due_meeting'] else 'no due meeting recorded')} - {r['status']}"
            for r in dl] or ["- none due or overdue"]
    out += ["", "## Khronos pull requests", ""]
    if khronos_rows is None:
        out.append("- not checked in this run")
    else:
        drift = [r for r in khronos_rows if r.get("finding") and r["finding"] != "no live state"]
        out.append(f"- {len(khronos_rows)} pull requests checked, {len(drift)} drift finding(s)")
        out += [f"  - {r['key']} ({r['identifier']}): {r['finding']}" for r in drift]
    out += ["", f"## Register changes in the last {days} days", ""]
    out += [f"- {x}" for x in register_log(root, days)] or ["- none"]
    out += ["", "## Recurring duties", ""] + [f"- {m['title']} ({m['source']})" for m in ms.get("recurring", [])]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--khronos", type=Path, help="JSON output of tools/khronos_monitor.py --json")
    ap.add_argument("--today")
    ap.add_argument("--since-days", type=int, default=7)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    kr = json.loads(a.khronos.read_text(encoding="utf-8")) if a.khronos else None
    md = build(a.root, today, kr, a.since_days)
    if a.out:
        a.out.write_text(md, encoding="utf-8", newline="\n")
    sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
