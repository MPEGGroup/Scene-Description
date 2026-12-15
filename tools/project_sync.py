#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Controlled issue classification and synchronisation with the MPEGGroup project.

  python -I tools/project_sync.py --repo MPEGGroup/Scene-Description --project N            # plan (read only)
  python -I tools/project_sync.py --repo MPEGGroup/Scene-Description --project N --apply --confirm MPEGGroup/Scene-Description
  python -I tools/project_sync.py --issues issues.json                                       # offline plan

Classification (docs/operations.md#issue-classification-and-the-project):
- Extension: identifiers named in the form's extension field or carried as 'ext:' labels. Only identifiers
  in the public register count; others are reported and never labelled.
- Area (project field): from the form label (form:<name>), see AREA.
- Stage and Readiness: from the register and tools/lifecycle.py, only when all named entries agree.
- Milestone (meeting cycle): as set by a maintainer; shown, never changed.

Apply (a maintainer with the 'project' scope; never a workflow):
- adds missing 'ext:<identifier>' labels to open issues (never removes a label, never edits text, title or
  state);
- adds open issues to the project and sets Area, Extension, Stage and Readiness;
- adds open pull requests to the project as coordination items (no labels, no lifecycle fields).
The project is a coordination and planning tool: it never records an approval and never creates an issue.
Project fields hold only identifiers and register values (publication rules, docs/publication.md).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import issue_check  # noqa: E402
import lifecycle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
AREA = {"extension-migration": "migration", "khronos-submission": "migration", "validator": "validator",
        "conformance": "conformance", "test-scenario": "conformance", "implementation": "implementation",
        "implementation-evidence": "implementation", "technology-proposal": "extension",
        "extension-development": "extension", "maintenance": "extension", "technical-defect": "defect",
        "normative-discrepancy": "defect", "feedback": "feedback", "procedure-change": "procedure",
        "publication": "publication"}
IDENT = re.compile(r"\bMPEG_[A-Za-z0-9_]+\b")


def load(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


def register_index(root=ROOT):
    """{identifier: [(stage, readiness, entry id), ...]} from the public register and the lifecycle model."""
    reg = load(root / "registry/extensions.yaml")
    model = lifecycle.Model(lifecycle.load(root / "registry/lifecycle.yaml"))
    out = {}
    for e in reg["extensions"]:
        stage = (e.get("lifecycle") or {}).get("stage")
        try:
            ready = lifecycle.readiness(e, model)[0]
        except Exception:  # noqa: BLE001 - an entry the model cannot judge gets no readiness
            ready = None
        out.setdefault(e["identifier"], []).append((stage, ready, e["id"]))
    return out


def form_of(issue):
    return next((lab.split(":", 1)[1] for lab in issue_labels(issue) if lab.startswith("form:")), None)


def issue_labels(issue):
    return [x["name"] if isinstance(x, dict) else x for x in issue.get("labels") or []]


def form_fields(issue, forms):
    """(identifiers in the form's extension field, register entry numbers in its register entry field)."""
    form = forms.get(form_of(issue) or "")
    if not form:
        return [], set()
    sec = issue_check.parse_body(issue.get("body") or "")
    idents, entries = [], set()
    for el in form["body"]:
        if el["type"] == "markdown":
            continue
        text = sec.get(el["attributes"]["label"], "") or ""
        if el.get("id") == "extension":
            idents += IDENT.findall(text)
        elif el.get("id") in ("register_entries", "register_entry"):
            entries |= {int(n) for n in re.findall(r"\b\d{1,4}\b", text)}
    return idents, entries


def classify(issue, index, forms):
    labels = issue_labels(issue)
    idents, entry_ids = form_fields(issue, forms)
    named = idents + [x[4:] for x in labels if x.startswith("ext:")]
    known = sorted({i for i in named if i in index})
    unknown = sorted({i for i in named if i not in index})
    entries = [x for i in known for x in index[i]]
    if entry_ids and any(x[2] in entry_ids for x in entries):
        entries = [x for x in entries if x[2] in entry_ids]  # the register entries the issue names
    stages = {x[0] for x in entries}
    ready = {x[1] for x in entries}
    fields = {"Area": AREA.get(form_of(issue) or ""), "Extension": ", ".join(known) or None,
              "Stage": stages.pop() if len(stages) == 1 else None,
              "Readiness": ready.pop() if len(ready) == 1 else None}
    return {"number": issue["number"], "url": issue.get("url"), "state": issue.get("state"),
            "milestone": (issue.get("milestone") or {}).get("title"), "extensions": known, "unknown": unknown,
            "add_labels": [f"ext:{i}" for i in known if f"ext:{i}" not in labels],
            "fields": {k: v for k, v in fields.items() if v}}


def plan(issues, index, forms, project=None, prs=()):
    """Actions for open issues and pull requests; `project` is {"fields": {name: {"options": {...}}},
    "items": {url: {field: value}}}."""
    actions, report = [], []
    if project is not None:
        for pr in sorted(prs, key=lambda p: p["number"]):
            if str(pr.get("state")).upper() == "OPEN" and pr["url"] not in project["items"]:
                actions.append(("add-item", pr["number"], pr["url"]))
    for issue in sorted(issues, key=lambda i: i["number"]):
        c = classify(issue, index, forms)
        report.append(c)
        if str(c["state"]).upper() != "OPEN":
            continue
        actions += [("add-label", c["number"], lab) for lab in c["add_labels"]]
        if project is None:
            continue
        item = project["items"].get(c["url"])
        if item is None:
            actions.append(("add-item", c["number"], c["url"]))
            item = {}
        for name, value in c["fields"].items():
            f = project["fields"].get(name)
            if f is None or (f.get("options") is not None and value not in f["options"]):
                continue  # field or option missing in the project: reported by the plan, never created here
            if item.get(name) != value:
                actions.append(("set-field", c["number"], f"{name}={value}"))
    return actions, report


class Gh:
    """gh CLI calls (the user's own authentication; 'project' scope needed for the project)."""

    def run(self, *args):
        p = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            raise RuntimeError(f"gh {args[0]} {args[1] if len(args) > 1 else ''}: {p.stderr.strip()[:200]}")
        return p.stdout

    def issues(self, repo):
        return json.loads(self.run("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000", "--json",
                                   "number,url,state,labels,milestone,body"))

    def prs(self, repo):
        return json.loads(self.run("pr", "list", "--repo", repo, "--state", "open", "--limit", "200", "--json",
                                   "number,url,state"))

    def project(self, owner, number):
        view = json.loads(self.run("project", "view", str(number), "--owner", owner, "--format", "json"))
        fields = json.loads(self.run("project", "field-list", str(number), "--owner", owner, "--format", "json",
                                     "--limit", "100"))["fields"]
        items = json.loads(self.run("project", "item-list", str(number), "--owner", owner, "--format", "json",
                                    "--limit", "1000"))["items"]
        fmap = {f["name"]: {"id": f["id"], "options": ({o["name"]: o["id"] for o in f["options"]}
                                                       if "options" in f else None)} for f in fields}
        imap = {}
        for it in items:
            url = (it.get("content") or {}).get("url")
            if url:
                imap[url] = {"id": it["id"], **{k[0].upper() + k[1:]: v for k, v in it.items()
                                                if isinstance(v, (str, int)) and k not in ("id", "title")}}
        return {"id": view["id"], "fields": fmap, "items": imap}

    def add_label(self, repo, number, label):
        self.run("issue", "edit", str(number), "--repo", repo, "--add-label", label)

    def add_item(self, owner, number, url):
        return json.loads(self.run("project", "item-add", str(number), "--owner", owner, "--url", url,
                                   "--format", "json"))["id"]

    def set_field(self, project, item_id, name, value):
        f = project["fields"][name]
        args = ["project", "item-edit", "--id", item_id, "--project-id", project["id"], "--field-id", f["id"]]
        args += ["--single-select-option-id", f["options"][value]] if f["options"] is not None else ["--text", value]
        self.run(*args)


def apply(actions, gh, repo, owner, number, project, issues):
    url = {i["number"]: i["url"] for i in issues}  # pull requests get no set-field actions
    done = []
    for kind, n, arg in actions:
        if kind == "add-label":
            gh.add_label(repo, n, arg)
        elif kind == "add-item":
            project["items"][arg] = {"id": gh.add_item(owner, number, arg)}
        elif kind == "set-field":
            name, value = arg.split("=", 1)
            gh.set_field(project, project["items"][url[n]]["id"], name, value)
        done.append((kind, n, arg))
    return done


def main(argv=None, gh=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo")
    ap.add_argument("--owner", default="MPEGGroup")
    ap.add_argument("--project", type=int, help="project number (omit: labels only)")
    ap.add_argument("--issues", type=Path, help="offline: issues as 'gh issue list --json' output")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--confirm")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    if a.apply and (not a.repo or a.confirm != a.repo or a.issues):
        print("refused: --apply needs --repo and --confirm with the same repository, and live issues")
        return 2
    gh = gh or Gh()
    issues = json.loads(a.issues.read_text(encoding="utf-8")) if a.issues else gh.issues(a.repo)
    project = gh.project(a.owner, a.project) if (a.project and not a.issues) else None
    prs = gh.prs(a.repo) if project is not None else []
    actions, report = plan(issues, register_index(a.root), issue_check.forms(a.root), project, prs)
    if a.json:
        print(json.dumps({"actions": actions, "report": report}, indent=1, ensure_ascii=False))
    else:
        print(f"{'APPLY' if a.apply else 'PLAN'} {a.repo or a.issues}: {len(report)} issue(s), {len(actions)} action(s)")
        for kind, n, arg in actions:
            print(f"  #{n:<5} {kind:<10} {arg}")
        for c in report:
            if c["unknown"]:
                print(f"  #{c['number']:<5} not in the register (not labelled): {', '.join(c['unknown'])}")
        if project:
            missing = sorted({k for c in report for k in c["fields"] if k not in project["fields"]})
            if missing:
                print(f"  project fields missing (create them: tools/bootstrap_github.py --project): {', '.join(missing)}")
    if a.apply:
        done = apply(actions, gh, a.repo, a.owner, a.project, project, issues)
        print(f"applied {len(done)} action(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
