#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Khronos pull-request status monitoring (read-only).

  python -I tools/khronos_monitor.py [--snapshot FILE | --live] [--json] [--fail-on-drift] [--save FILE]

Reads the state of the public pull requests recorded in the register
(khronos_legacy.pr, community.pr) and in registry/milestones.yaml 'watch',
and reports drift between the register and Khronos: e.g. a pull request the
register records as open is merged or closed, a watched prefix registration is
merged but the checklist item is not done. It never writes the register and
never comments on, labels or changes any pull request.

--live uses the GitHub REST API (GET only; token from GITHUB_TOKEN if set, which
needs no permission for public repositories). --snapshot reads a JSON file
{"owner/repo#n": {"state": "open|closed", "merged": bool, "updated_at": ...}}.
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/{}/pulls/{}"


def load(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


def targets(doc, ms):
    out = []
    for e in doc["extensions"]:
        lg = e.get("khronos_legacy") or {}
        if lg.get("pr"):
            out.append({"key": f"{lg.get('repo') or 'KhronosGroup/glTF'}#{lg['pr']}", "entry": e["id"],
                        "identifier": e["identifier"], "role": "legacy", "register": str(lg.get("pr_state") or "")})
        cp = (e.get("community") or {}).get("pr")
        if cp:
            out.append({"key": f"KhronosGroup/glTF-Community#{cp}", "entry": e["id"], "identifier": e["identifier"],
                        "role": "community", "register": e["lifecycle"]["khronos"]})
    for w in ms.get("watch", []):
        out.append({"key": f"{w['repo']}#{w['number']}", "entry": None, "identifier": w["purpose"], "role": "watch",
                    "register": w.get("checklist"), "done_when": w.get("done_when")})
    seen, uniq = set(), []
    for t in out:
        k = (t["key"], t["entry"], t["role"])
        if k not in seen:
            seen.add(k)
            uniq.append(t)
    return uniq


def fetch_live(keys):
    tok = os.environ.get("GITHUB_TOKEN")
    out = {}
    for k in sorted(set(keys)):
        repo, n = k.split("#")
        req = urllib.request.Request(API.format(repo, n), headers={"Accept": "application/vnd.github+json",
                                     "User-Agent": "mpeg-sd-khronos-monitor", **({"Authorization": f"Bearer {tok}"} if tok else {})})
        with urllib.request.urlopen(req, timeout=30) as r:  # noqa: S310 (fixed https URL)
            d = json.loads(r.read().decode("utf-8"))
        out[k] = {"state": d.get("state"), "merged": bool(d.get("merged_at")), "updated_at": d.get("updated_at"),
                  "draft": d.get("draft")}
    return out


def drift(doc, ms, live):
    rows = []
    entries = {e["id"]: e for e in doc["extensions"]}
    for t in targets(doc, ms):
        s = live.get(t["key"])
        if s is None:
            rows.append({**t, "live": "unknown", "finding": "no live state"})
            continue
        lv = "merged" if s["merged"] else s["state"]
        finding = None
        if t["role"] == "legacy":
            reg = t["register"].split(" ")[0]
            if reg != lv:
                finding = f"register records '{reg}', Khronos shows '{lv}'"
        elif t["role"] == "community":
            exp = {"merged": "merged", "open": ("submitted", "changes-requested"), "closed": ()}[lv]
            if t["register"] not in (exp if isinstance(exp, tuple) else (exp,)):
                finding = f"lifecycle.khronos is '{t['register']}', Khronos shows '{lv}'"
        elif t["role"] == "watch" and lv == t.get("done_when"):
            pending = [e for e in entries.values()
                       if (e["lifecycle"].get("checklist") or {}).get(t["register"], {}).get("done") is False]
            if pending:
                finding = f"{t['identifier']} is {lv}; checklist item '{t['register']}' still open in {len(pending)} entries"
        rows.append({**t, "live": lv, "updated_at": s.get("updated_at"), "finding": finding})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", type=Path, default=ROOT / "registry/extensions.yaml")
    ap.add_argument("--milestones", type=Path, default=ROOT / "registry/milestones.yaml")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--snapshot", type=Path)
    g.add_argument("--live", action="store_true")
    ap.add_argument("--save", type=Path, help="write the live snapshot to this file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on-drift", action="store_true")
    a = ap.parse_args(argv)
    doc, ms = load(a.registry), load(a.milestones)
    keys = [t["key"] for t in targets(doc, ms)]
    if a.live:
        live = fetch_live(keys)
    elif a.snapshot:
        live = json.loads(a.snapshot.read_text(encoding="utf-8"))
    else:
        live = {}
    if a.save:
        a.save.write_text(json.dumps(live, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    rows = drift(doc, ms, live)
    if a.json:
        print(json.dumps(rows, indent=1))
    else:
        print("# Khronos pull-request status\n\n| PR | Entry | Role | Register | Khronos | Finding |\n|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r['key']} | {r['entry'] if r['entry'] is not None else '—'} {r['identifier']} | {r['role']} | "
                  f"{r['register']} | {r['live']} | {r['finding'] or 'consistent'} |")
    findings = [r for r in rows if r["finding"] and r["finding"] != "no live state"]
    print(f"khronos monitor: {len(rows)} pull requests, {len(findings)} drift finding(s)", file=sys.stderr)
    return 1 if (a.fail_on_drift and findings) else 0


if __name__ == "__main__":
    sys.exit(main())
