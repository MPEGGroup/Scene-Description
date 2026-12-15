#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Completeness check of an issue created from an issue form.

  python -I tools/issue_check.py --event "$GITHUB_EVENT_PATH" --out result.json
  python -I tools/issue_check.py --body-file body.md --labels form:technology-proposal

The form is identified by its label "form:<name>"; required fields come from the
form definition in .github/ISSUE_TEMPLATE/, plus the conditional rules below.
The result lists missing fields by their (trusted) form labels only; it never
echoes issue text. Exit code 0 = complete, 1 = incomplete, 2 = not a form issue.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
NO_RESPONSE = {"", "_no response_"}
EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63}){0,8}\.[A-Za-z]{2,24}")
MAX_BODY = 20000  # characters checked; longer bodies are flagged
SEED_MARKER = "<!-- sdops-seed:"
MEMBERS_ONLY = re.compile(r"https?://(dms\.mpeg\.expert|git\.mpeg\.expert|mpegfs\.int-evry\.fr|isotc\.iso\.org)\S*", re.I)


def forms(root=ROOT):
    out = {}
    for p in sorted((root / ".github/ISSUE_TEMPLATE").glob("*.yml")):
        if p.name == "config.yml":
            continue
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        name = next((lab.split(":", 1)[1] for lab in d.get("labels", []) if lab.startswith("form:")), None)
        if name:
            out[name] = d
    return out


def parse_body(body):
    """{heading: text} from the '### heading' sections GitHub renders for issue forms."""
    sections, cur, buf = {}, None, []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^###\s+(.*?)\s*$", line)
        if m:
            if cur is not None:
                sections[cur] = "\n".join(buf).strip()
            cur, buf = m.group(1), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        sections[cur] = "\n".join(buf).strip()
    return sections


def checked(text):
    return {m.group(2).strip() for m in re.finditer(r"^- \[([xX])\]\s+(.*)$", text or "", re.M)}


def empty(v, choice=False):
    """True if a field was left blank. For a dropdown (choice=True) only GitHub's '_No response_' counts as
    blank: an option such as 'none' is a real answer."""
    if v is None:
        return True
    t = v.strip().casefold()
    return t in ("", "_no response_") if choice else t in NO_RESPONSE


def check(body, labels, root=ROOT):
    fs = forms(root)
    name = next((lab.split(":", 1)[1] for lab in labels if lab.startswith("form:")), None)
    if name not in fs:
        return {"form": None, "complete": None, "missing": [], "warnings": [], "notes": ["not created from an issue form"]}
    if SEED_MARKER in (body or ""):
        return {"form": None, "complete": None, "missing": [], "warnings": [], "notes": ["seed issue created by tools/bootstrap_github.py"]}
    long_body = len(body or "") > MAX_BODY
    body = (body or "")[:MAX_BODY]
    form = fs[name]
    sec = parse_body(body)
    missing, warnings = [], []
    by_id = {}
    for el in form["body"]:
        if el["type"] == "markdown":
            continue
        label = el["attributes"]["label"]
        by_id[el.get("id")] = label
        val = sec.get(label)
        if el["type"] == "checkboxes":
            ticked = checked(val)
            for o in el["attributes"]["options"]:
                if o.get("required") and o["label"] not in ticked:
                    missing.append(f"{label}: '{o['label']}' not confirmed")
        elif (el.get("validations") or {}).get("required") and empty(val, el["type"] == "dropdown"):
            missing.append(label)
    v = lambda i: sec.get(by_id.get(i, ""), "")  # noqa: E731
    # conditional rules (form-specific)
    if name == "technology-proposal" and not empty(v("overlap")) and v("overlap") != "No identified overlap" and empty(v("overlap_rationale")):
        missing.append(by_id["overlap_rationale"] + " (required when overlap exists; N1835 3.8)")
    if name == "normative-discrepancy" and len([x for x in v("sources").split(",") if x.strip()]) < 2:
        missing.append(by_id["sources"] + " (at least two sources)")
    if name == "khronos-submission" and v("review_state") == "Changes requested":
        for i in ("requested_changes", "iso_effect", "next_action"):
            if empty(v(i)):
                missing.append(by_id[i] + " (required when changes are requested; N1835 3.7)")
    if name == "publication" and v("licence_status").startswith("Separate licence verified") and empty(v("licence_source")):
        missing.append(by_id["licence_source"] + " (a separate licence needs its verification source)")
    if name == "extension-development":
        model = yaml.safe_load((root / "registry/lifecycle.yaml").read_text(encoding="utf-8"))
        stages = [s["id"] for s in model["stages"]]
        cur, tgt = v("lifecycle_stage"), v("target_stage")
        if cur in stages and tgt in stages and stages.index(tgt) != stages.index(cur) + 1:
            warnings.append("target stage is not the next stage; stages cannot be skipped (docs/lifecycle.md)")
        ids = re.findall(r"^[ \t]*([a-z_]{1,64})[ \t]*:", v("checklist_evidence"), re.M)
        unknown = sorted(set(ids) - set(model["checklist"]))
        if unknown:
            warnings.append(f"unknown checklist ids: {', '.join(unknown)}")
    for i in ("incorporated_meeting", "register_entry"):
        if i in by_id and not empty(v(i)) and not re.fullmatch(r"\d+", v(i).strip()):
            warnings.append(f"{by_id[i]}: expected a number")
    if name == "procedure-change":
        req = root / "registry/requirements.yaml"
        if req.exists():
            known = {r["id"] for r in yaml.safe_load(req.read_text(encoding="utf-8")).get("requirements", [])}
            cited = re.findall(r"[A-Za-z0-9]+-[0-9.]+-[A-Za-z0-9]+", v("requirements"))
            if cited and not set(cited) & known:
                warnings.append("none of the cited requirement ids is in registry/requirements.yaml")
    # publication-safety heuristics (the text itself is never echoed)
    if long_body:
        warnings.append(f"the issue body exceeds {MAX_BODY} characters; only the first part was checked")
    if EMAIL.search(body or ""):
        warnings.append("the issue contains an e-mail address: remove personal data (docs/publication.md)")
    if MEMBERS_ONLY.search(body or ""):
        warnings.append("the issue links a members-only system: cite the document number instead")
    return {"form": name, "complete": not missing, "missing": missing, "warnings": warnings, "notes": []}


def summary_md(res):
    if res["form"] is None:
        return "Issue completeness: not created from an issue form; no check.\n"
    out = [f"Issue completeness ({res['form']}): {'complete' if res['complete'] else 'INCOMPLETE'}"]
    out += [f"- missing: {m}" for m in res["missing"]] + [f"- warning: {w}" for w in res["warnings"]]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--event", type=Path, help="GitHub event payload (issues event)")
    ap.add_argument("--body-file", type=Path)
    ap.add_argument("--labels", default="", help="comma-separated labels (with --body-file)")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    if a.event:
        ev = json.loads(a.event.read_text(encoding="utf-8"))
        issue = ev.get("issue") or {}
        body, labels = issue.get("body") or "", [lab["name"] for lab in issue.get("labels", [])]
    else:
        body = a.body_file.read_text(encoding="utf-8") if a.body_file else ""
        labels = [x.strip() for x in a.labels.split(",") if x.strip()]
    res = check(body, labels, a.root)
    if a.out:
        a.out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    sys.stdout.write(summary_md(res))
    return 2 if res["form"] is None else (0 if res["complete"] else 1)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # an internal error must not read as "incomplete" (exit 1)
        print(f"issue_check internal error: {type(exc).__name__}")
        sys.exit(3)
