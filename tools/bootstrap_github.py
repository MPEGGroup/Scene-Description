#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Idempotent bootstrap of labels, milestones, seed issues and the project board.

  python -I tools/bootstrap_github.py                          # dry run: print the plan (default)
  python -I tools/bootstrap_github.py --repo OWNER/NAME        # dry run against the live state (read-only API calls)
  python -I tools/bootstrap_github.py --repo OWNER/NAME --apply --confirm OWNER/NAME [--issues] [--project]
  python -I tools/bootstrap_github.py --restricted FILE        # also scan the plan for restricted content

Safety:
- Dry run unless --apply is given; --apply also needs --confirm with the exact repository name.
- Labels and milestones are created or updated; issues only with --issues; the project only with --project.
- Nothing is ever deleted or closed.
- Duplicates are prevented: labels and milestones are matched by name; seed issues carry a marker
  "<!-- sdops-seed: KEY -->" in their body and are created only if no issue (open or closed) has it.
- Seed issues are built from the public register through the same allow-list as the dashboard.
  With --restricted, the plan is scanned with the restricted-record rules of tools/publication_check.py
  and --apply is refused if anything is found.
- Uses the gh CLI (the caller's own authentication). Not used by any workflow.
"""
import argparse
import datetime as dt
import json
import subprocess
import urllib.parse
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dashboard  # noqa: E402
import deadlines  # noqa: E402
import lifecycle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MARKER = "<!-- sdops-seed: {} -->"
EDITION_LABEL = {"1st edition": "edition:1", "2nd edition": "edition:2", "2nd edition + Amd 1": "edition:2-amd1"}


def load(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- plan

def plan_labels(labels_doc, register):
    out = []
    for group, g in labels_doc["groups"].items():
        for n in g["names"]:
            out.append({"name": f"{group}:{n}", "color": g["color"], "description": g["description"][:100]})
    for s in labels_doc.get("single", []):
        out.append({"name": s["name"], "color": s["color"], "description": s["description"][:100]})
    for ident in sorted({e["identifier"] for e in register["extensions"]}):
        out.append({"name": f"ext:{ident}", "color": "f9d0c4", "description": f"Concerns {ident}"[:100]})
    names = [x["name"] for x in out]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise SystemExit(f"duplicate label names in plan: {sorted(dup)}")
    return out


def plan_milestones(ms, today):
    out = []
    cur = deadlines.current_meeting(ms, today) or 0
    for m in ms["meetings"]:
        if m["number"] <= cur:
            continue
        item = {"title": f"MPEG#{m['number']}", "description": "MPEG meeting milestone (registry/milestones.yaml)"}
        if m.get("start"):
            item["due_on"] = f"{m['start']}T00:00:00Z"
        out.append(item)
    for x in ms.get("external", []):
        if not x.get("due"):
            continue
        out.append({"title": x["title"][:60], "description": f"{x['title']} ({x['source']})", "due_on": f"{x['due']}T00:00:00Z"})
    return out


def _seed_body(r, kind):
    lines = [MARKER.format(f"{kind}-{r['id']}"), "",
             f"Seed issue created from the public register entry {r['id']} (`registry/extensions.yaml`).",
             "The register is authoritative; update it through a pull request.", "",
             f"- Identifier: `{r['identifier']}`", f"- Edition: {r['edition']}", f"- Lifecycle stage: {r['stage']}",
             f"- Readiness: {r['readiness']}", f"- MPEG approval: {r['mpeg_approval']}", f"- Khronos: {r['khronos']}",
             f"- Implementation: {r['implementation']}; conformance: {r['conformance']}; validator: {r['validator']}",
             f"- Dependencies: {', '.join(r['dependencies']) or 'none'}"]
    if kind == "blocked" and r["blocked"]:
        lines += ["", f"Blocked ({r['blocked']['reason']}):"] + [f"- {x}" for x in r["blocked"]["refs"]]
    if r["next_stage"]:
        lines += ["", f"Open for stage `{r['next_stage']}`:"] + [f"- [ ] {g}" for g in r["next_gaps"]]
    if r["open_issues"]:
        lines += ["", "Outstanding public issues recorded in the register:"] + [f"- {x}" for x in r["open_issues"]]
    lines += ["", "Links: " + ", ".join(f"[{lk['label']}]({lk['url']})" for lk in r["links"])]
    return "\n".join(lines) + "\n"


def plan_issues(data):
    out = []
    for r in data["entries"]:
        labels = ["form:extension-development", "type:extension", f"stage:{r['stage']}", f"ext:{r['identifier']}"]
        if r["edition"] in EDITION_LABEL:
            labels.append(EDITION_LABEL[r["edition"]])
        if r["readiness"] == "ready":
            labels.append("readiness:ready")
        out.append({"key": f"track-{r['id']}", "title": f"[Extension] {r['name']}: lifecycle tracking",
                    "labels": labels, "body": _seed_body(r, "track")})
        if r["blocked"]:
            reason = r["blocked"]["reason"]
            form = "form:normative-discrepancy" if reason == "normative-discrepancy" else "form:extension-development"
            out.append({"key": f"blocked-{r['id']}", "title": f"[Blocked] {r['name']}: {reason}",
                        "labels": [form, f"blocked:{reason}", f"ext:{r['identifier']}", "role:extension-coordinator"],
                        "body": _seed_body(r, "blocked")})
    return out


def build_plan(root, today):
    reg = load(root / "registry/extensions.yaml")
    model = lifecycle.Model(load(root / "registry/lifecycle.yaml"))
    ms = load(root / "registry/milestones.yaml")
    data = dashboard.build(reg, model, ms, today)  # raises PublicationError for non-public entries
    return {"labels": plan_labels(load(root / ".github/labels.yml"), reg),
            "milestones": plan_milestones(ms, today),
            "issues": plan_issues(data),
            "project": load(root / ".github/project.yml")}


def scan_plan(plan, restricted_path):
    import publication_check as pc
    pairs = pc.needles(load(restricted_path))
    findings = []
    pc.scan_text("plan", json.dumps(plan, ensure_ascii=False), pairs, findings)
    return findings


# ---------------------------------------------------------------- GitHub access

class Gh:
    """Thin wrapper around `gh api`; replaced by a fake in tests."""

    def __init__(self, repo):
        self.repo = repo

    def _run(self, args, stdin=None):
        p = subprocess.run(["gh", "api", *args], input=stdin, capture_output=True, text=True, encoding="utf-8")
        if p.returncode != 0:
            raise RuntimeError(f"gh api {' '.join(args[:3])} failed: {p.stderr.strip()[:300]}")
        return p.stdout

    def get_all(self, path):
        out = self._run(["--paginate", "--slurp", f"repos/{self.repo}/{path}"])
        pages = json.loads(out or "[]")
        return [x for page in pages for x in (page if isinstance(page, list) else [page])]

    def post(self, path, payload, method="POST"):
        return json.loads(self._run(["-X", method, f"repos/{self.repo}/{path}", "--input", "-"], stdin=json.dumps(payload)) or "{}")


def diff(plan, gh):
    """Actions needed to reach the plan from the live state (read-only)."""
    actions = []
    live_labels = {x["name"]: x for x in gh.get_all("labels?per_page=100")}
    for lab in plan["labels"]:
        cur = live_labels.get(lab["name"])
        if cur is None:
            actions.append(("create-label", lab))
        elif cur.get("color", "").lower() != lab["color"].lower() or (cur.get("description") or "") != lab["description"]:
            actions.append(("update-label", lab))
    live_ms = {x["title"]: x for x in gh.get_all("milestones?state=all&per_page=100")}
    for m in plan["milestones"]:
        if m["title"] not in live_ms:
            actions.append(("create-milestone", m))
    bodies = [(x.get("body") or "") for x in gh.get_all("issues?state=all&per_page=100")]
    for i in plan["issues"]:
        if not any(MARKER.format(i["key"]) in b for b in bodies):
            actions.append(("create-issue", i))
    return actions


def offline_actions(plan):
    return ([("create-label", x) for x in plan["labels"]] + [("create-milestone", x) for x in plan["milestones"]]
            + [("create-issue", x) for x in plan["issues"]])


def apply(actions, gh, with_issues):
    done = []
    for kind, item in actions:
        if kind == "create-label":
            gh.post("labels", item)
        elif kind == "update-label":
            gh.post(f"labels/{urllib.parse.quote(item['name'], safe='')}", {"new_name": item["name"], "color": item["color"], "description": item["description"]}, "PATCH")
        elif kind == "create-milestone":
            gh.post("milestones", item)
        elif kind == "create-issue":
            if not with_issues:
                continue
            gh.post("issues", {"title": item["title"], "body": item["body"], "labels": item["labels"]})
        done.append((kind, item.get("name") or item.get("title")))
    return done


def project_commands(project):
    """gh commands to create the project and its fields (printed in dry run; run with --project --apply)."""
    cmds = [["gh", "project", "create", "--owner", project["owner"], "--title", project["title"], "--format", "json"]]
    for f in project["fields"]:
        dtype = {"single_select": "SINGLE_SELECT", "text": "TEXT", "number": "NUMBER", "date": "DATE"}[f["type"]]
        c = ["gh", "project", "field-create", "{number}", "--owner", project["owner"], "--name", f["name"], "--data-type", dtype]
        if f.get("options"):
            c += ["--single-select-options", ",".join(f["options"])]
        cmds.append(c)
    return cmds


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--repo")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--confirm")
    ap.add_argument("--issues", action="store_true", help="also create seed issues (public!)")
    ap.add_argument("--project", action="store_true", help="also create the project board")
    ap.add_argument("--restricted", type=Path, help="restricted record: scan the plan before anything is created")
    ap.add_argument("--today")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    plan = build_plan(a.root, today)
    findings = scan_plan(plan, a.restricted) if a.restricted else []
    for w, f in findings:
        print(f"PUBLICATION FINDING {w}: {f}")
    if a.apply:
        if not a.repo or a.confirm != a.repo:
            print("refused: --apply needs --repo OWNER/NAME and --confirm with the same value")
            return 2
        if findings:
            print("refused: the plan contains restricted content")
            return 2
        if not a.restricted:
            print("refused: --apply needs --restricted (publication scan of the plan, docs/operations.md#labels-milestones-and-the-project-board)")
            return 2
    gh = Gh(a.repo) if a.repo else None
    actions = diff(plan, gh) if gh else offline_actions(plan)
    summary = {}
    for k, _ in actions:
        summary[k] = summary.get(k, 0) + 1
    if a.json:
        print(json.dumps({"mode": "apply" if a.apply else "dry-run", "repo": a.repo, "summary": summary,
                          "actions": [{"action": k, "item": v} for k, v in actions],
                          "project": project_commands(plan["project"]) if a.project else []}, indent=1, ensure_ascii=False))
    else:
        print(f"{'APPLY' if a.apply else 'DRY RUN'} {a.repo or '(offline: no live state read)'}")
        for k, v in actions:
            print(f"  {k:<16} {v.get('name') or v.get('title')}")
        if a.project:
            for c in project_commands(plan["project"]):
                print("  project: " + " ".join(c))
        print(f"summary: {summary or 'nothing to do'}; issues {'included' if a.issues else 'excluded (use --issues)'}")
    if a.apply:
        done = apply(actions, gh, a.issues)
        print(f"applied {len(done)} action(s)")
        if a.project:
            print("project: run the printed gh project commands; views are created manually (.github/project.yml)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
