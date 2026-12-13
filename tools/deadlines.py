#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Meeting milestones and delivery deadlines (docs/lifecycle.md#delivery-obligations).

  python -I tools/deadlines.py [--meeting 157] [--today YYYY-MM-DD] [--json] [--fail-on-overdue]

Delivery obligations (N1835 5.3) are counted in MPEG meetings from
lifecycle.incorporated_meeting; external milestones (e.g. the Khronos vendor
migration deadline) are dated. The current meeting is --meeting, or the
latest meeting in registry/milestones.yaml whose start date is not in the
future. Read-only: prints a report; never changes the register.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


def current_meeting(ms, today):
    known = [m["number"] for m in ms["meetings"] if m.get("start") and dt.date.fromisoformat(m["start"]) <= today]
    return max(known) if known else None


def entry_deadlines(entry, ms, meeting, today):
    """List of dicts: id, title, due_meeting/due_date, status (done|open|due|overdue|n/a), source."""
    lc = entry["lifecycle"]
    out = []
    done = {k for k, v in (lc.get("checklist") or {}).items() if v.get("done")}
    legacy = (lc.get("grandfathered") or {}).get("reason")
    inc = lc.get("incorporated_meeting")
    for ob in ms.get("delivery_obligations", []):
        title = f"{ob['id']} deliverables (N1835 5.3)"
        if ob["checklist"] in done or ob["checklist"] in ((lc.get("grandfathered") or {}).get("items") or []):
            status, due = "done", (inc + ob["offset_meetings"]) if inc else None
        elif inc is None:
            status, due = ("n/a" if legacy or lc["stage"] in ("proposed", "tuc") else "unknown"), None
        else:
            due = inc + ob["offset_meetings"]
            if meeting is None:
                status = "open"
            elif meeting > due:
                status = "overdue"
            elif meeting == due:
                status = "due"
            else:
                status = "open"
        out.append({"id": ob["id"], "title": title, "due_meeting": due, "due_date": None, "status": status,
                    "source": ob["source"]})
    for ext in ms.get("external", []):
        cond = ext.get("applies_to") or {}
        if all(lc.get(k) in v for k, v in cond.items()):
            if not ext.get("due"):  # no date in force (e.g. a withdrawn or not yet published deadline)
                out.append({"id": ext["id"], "title": ext["title"], "due_meeting": None, "due_date": None,
                            "status": "open", "source": ext["source"]})
                continue
            due = dt.date.fromisoformat(ext["due"])
            status = "overdue" if today > due else ("due" if (due - today).days <= 31 else "open")
            out.append({"id": ext["id"], "title": ext["title"], "due_meeting": None, "due_date": ext["due"],
                        "status": status, "source": ext["source"]})
    for m in lc.get("milestones") or []:
        out.append({"id": m["id"], "title": m["title"], "due_meeting": m.get("due_meeting"),
                    "due_date": m.get("due_date"), "status": m["status"], "source": "register"})
    return out


def report(doc, ms, meeting, today):
    rows = []
    for e in sorted(doc["extensions"], key=lambda x: x["id"]):
        for d in entry_deadlines(e, ms, meeting, today):
            rows.append({"entry": e["id"], "identifier": e["identifier"], **d})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", type=Path, default=ROOT / "registry/extensions.yaml")
    ap.add_argument("--milestones", type=Path, default=ROOT / "registry/milestones.yaml")
    ap.add_argument("--meeting", type=int)
    ap.add_argument("--today")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on-overdue", action="store_true")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    ms = load(a.milestones)
    meeting = a.meeting or current_meeting(ms, today)
    rows = report(load(a.registry), ms, meeting, today)
    if a.json:
        print(json.dumps({"today": today.isoformat(), "meeting": meeting, "rows": rows}, indent=2))
    else:
        print(f"# Milestones and deadlines ({today.isoformat()}, current MPEG meeting: {meeting or 'unknown'})\n")
        print("| Entry | Identifier | Milestone | Due | Status | Source |\n|---|---|---|---|---|---|")
        for r in rows:
            if r["status"] in ("done", "n/a"):
                continue
            due = r["due_date"] or (f"MPEG#{r['due_meeting']}" if r["due_meeting"] else "—")
            print(f"| {r['entry']} | {r['identifier']} | {r['title']} | {due} | {r['status']} | {r['source']} |")
        for m in load(a.milestones).get("recurring", []):
            print(f"\nRecurring at every meeting: {m['title']} ({m['source']})")
    overdue = [r for r in rows if r["status"] == "overdue"]
    return 1 if (a.fail_on_overdue and overdue) else 0


if __name__ == "__main__":
    sys.exit(main())
