#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Contributor environment: implementation evidence, repository inventory and extension views.

  python -I tools/environment.py            # validate and write the generated views
  python -I tools/environment.py --check    # validate; exit 1 if a generated view is stale
  python -I tools/environment.py --show ID  # print the deliverable summary of one register entry

Sources (PUBLIC files only):
  registry/extensions.yaml       extension register (identity, ISO stage, Khronos, lifecycle)
  registry/implementations.yaml  implementation evidence per register entry
  registry/repositories.yaml     repository and site inventory
  registry/khronos.yaml          MPEG-Khronos coordination record (prefix, submissions, guidance)

Generated views:
  docs/extensions/<file>.md      one page per register entry (specification, schema, Khronos,
                                 MPEG deliverables, external implementation experience, gaps)
  docs/extensions/README.md      extension catalogue (what each extension does) and deliverable status
  docs/gaps.md                   missing or unverified ISO/IEC 23090-24 deliverables
  docs/khronos-status.md         Khronos registration state and where the discussions are
  docs/implementations.md        evidence matrix
  docs/repositories.md           repository locations and responsibilities
  README.md                      blocks between the ENVIRONMENT markers (register, implementations,
                                 repositories)

Evidence rules (enforced here, beyond the JSON schemas):
  - MPEG reference software and conformance evidence (categories reference-software,
    conformance-validator, conformance-assets) can only come from ISO/IEC deliverables or MPEG
    repositories (providers iso, mpeg-gitlab, mpeg-github). External implementations (5G-MAG and
    others) use the external-* categories, authoring-tool or demonstration, and never count as
    MPEG reference software or as proof of conformance.
  - Status 'verified' means: seen in a public artifact at the stated version on the stated date.
    Anything not seen is 'claimed', 'not-found' or 'unknown'; it is never shown as verified.
  - Every register entry has exactly one evidence entry and the identifiers agree.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import jsonschema
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import issue_links  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "https://github.com/MPEGGroup/Scene-Description"
LEGACY_PR = "https://github.com/KhronosGroup/glTF/pull/{}"
COMMUNITY_PR = "https://github.com/KhronosGroup/glTF-Community/pull/{}"
ISSUE_NEW = REPO_URL + "/issues/new?template={}"

OFFICIAL_CATEGORIES = ("reference-software", "conformance-validator", "conformance-assets")
OFFICIAL_PROVIDERS = ("iso", "mpeg-gitlab", "mpeg-github")
SPEC_CATEGORIES = ("schema", "example", "test-scenario")
SPEC_PROVIDERS = OFFICIAL_PROVIDERS + ("khronos",)  # schemas may also be cited from Khronos
EXTERNAL_CATEGORIES = ("external-implementation", "external-validator", "external-content", "authoring-tool", "demonstration")
STATUS_ORDER = ["verified", "in-review", "claimed", "not-found", "unknown"]
STATUS_LABEL = {
    "verified": "verified",
    "in-review": "in review",
    "claimed": "claimed, not verified",
    "not-found": "not found",
    "unknown": "unknown",
}
# Deliverables required for every extension. Due dates from the approved WG 3 N1771 only (clauses 3.1 and 2.8); the
# N1896 draft proposes different consequences and is quoted only as a proposal (docs/part24.md).
DELIVERABLES = [
    ("example", "Example content", "within one MPEG meeting (N1771 3.1)"),
    ("reference-software", "Reference software", "within two MPEG meetings (N1771 3.1)"),
    ("conformance-validator", "Validator rules", "within two MPEG meetings (conformance software, N1771 3.1)"),
    ("conformance-assets", "Test assets / conformance content", "with the validator unit tests (N1771 2.8)"),
]
# What 'verified' means for a deliverable: handling seen in code, not a fulfilled deliverable.
VERIFIED_MEANING = ("For reference software and validator, *verified* means that handling of the identifier was seen "
                    "in the code of the public snapshot (read, not executed). Validator unit tests and the processing "
                    "of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no "
                    "unit tests.")
CONSEQUENCE = ("If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented "
               "as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead "
               "([docs/part24.md](../part24.md)).")
CATEGORY_LABEL = {
    "schema": "Schema", "example": "Example", "test-scenario": "Test scenario",
    "reference-software": "Reference software", "conformance-validator": "Validator",
    "conformance-assets": "Test assets", "external-implementation": "Implementation",
    "external-validator": "Validator (external)", "external-content": "Reference scenes / content",
    "authoring-tool": "Authoring tool", "demonstration": "Demonstration / tutorial",
}
PROVIDER_LABEL = {"iso": "ISO/IEC", "mpeg-gitlab": "MPEG GitLab", "mpeg-github": "MPEGGroup GitHub",
                  "khronos": "Khronos", "5g-mag": "5G-MAG", "other": "Other"}
EDITIONS = {"1": "1st edition", "2": "2nd edition", "2.1": "2nd edition + Amd 1"}
MARK = "<!-- {} GENERATED {} (tools/environment.py; do not edit) -->"
BLOCKS = ("REGISTER", "IMPLEMENTATIONS", "REPOSITORIES")
HOST_ORDER = ["github", "mpeg-gitlab", "iso", "khronos", "external"]
HOST_LABEL = {"github": "MPEGGroup on GitHub (public)", "mpeg-gitlab": "MPEG GitLab (MPEG account required)",
              "iso": "ISO/IEC (public electronic inserts)", "khronos": "Khronos (public)",
              "external": "External sites and implementations (informative)"}


# REUSE-IgnoreStart  (header written into the generated Markdown views)
SPDX_MD = ("<!--\nSPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors\n"
           "SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs\n-->\n\n")
# REUSE-IgnoreEnd


class EnvError(Exception):
    pass


def load(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def cell(s):
    return str(s if s is not None else "—").replace("|", "\\|").replace("\n", " ")


# ------------------------------------------------------------------ model
def view_file(e):
    """File name of the extension view of a register entry (stable, URL-friendly)."""
    if e["entry_kind"] == "update":
        return f"update-{e['id']}-{e['identifier']}.md"
    return f"{e['identifier']}.md"


def display_name(e):
    return e["name"] if e["entry_kind"] == "update" else e["identifier"]


def best(evs):
    """Best status of a list of evidence items (verified > in-review > claimed > not-found > unknown)."""
    if not evs:
        return "unknown"
    return min((ev["status"] for ev in evs), key=STATUS_ORDER.index)


def deliverables(imp):
    """Per required deliverable: (status, official evidence items). External evidence never counts."""
    out = {}
    for cat, _, _ in DELIVERABLES:
        evs = [ev for ev in imp["evidence"] if ev["category"] == cat and ev["provider"] in OFFICIAL_PROVIDERS]
        out[cat] = (best(evs), evs)
    return out


def external(imp):
    return [ev for ev in imp["evidence"] if ev["category"] in EXTERNAL_CATEGORIES]


def validate(reg, imps, repos, schema_dir):
    """Return a list of error strings (empty = valid)."""
    errs = []
    for doc, name in ((imps, "implementations"), (repos, "repositories")):
        schema = load_json(schema_dir / f"{name}.schema.json")
        v = jsonschema.Draft202012Validator(schema)
        for err in sorted(v.iter_errors(doc), key=lambda x: list(x.path)):
            errs.append(f"registry/{name}.yaml: {'/'.join(map(str, err.path)) or '<root>'}: {err.message}")
    if errs:
        return errs
    by_id = {e["id"]: e for e in reg["extensions"]}
    seen = set()
    for imp in imps["entries"]:
        i = imp["id"]
        if i in seen:
            errs.append(f"implementations: duplicate entry id {i}")
        seen.add(i)
        e = by_id.get(i)
        if e is None:
            errs.append(f"implementations: id {i} is not in the public register")
            continue
        if e["identifier"] != imp["identifier"]:
            errs.append(f"implementations: id {i} identifier {imp['identifier']} != register {e['identifier']}")
        for n, ev in enumerate(imp["evidence"]):
            where = f"implementations: id {i} evidence {n} ({ev['category']}, {ev['provider']})"
            if ev["category"] in OFFICIAL_CATEGORIES and ev["provider"] not in OFFICIAL_PROVIDERS:
                errs.append(f"{where}: external evidence cannot be MPEG reference software or conformance evidence; "
                            f"use one of {', '.join(EXTERNAL_CATEGORIES)}")
            if ev["category"] in SPEC_CATEGORIES and (ev["provider"] not in SPEC_PROVIDERS or
                                                      (ev["provider"] == "khronos" and ev["category"] != "schema")):
                errs.append(f"{where}: schemas, examples and test scenarios come from ISO/IEC, MPEG repositories "
                            "(or Khronos for schemas); external content uses external-content")
            if ev["category"] in EXTERNAL_CATEGORIES and ev["provider"] in ("iso", "mpeg-gitlab"):
                errs.append(f"{where}: ISO/IEC and MPEG GitLab deliverables use the official categories")
            if ev["status"] == "verified" and ev["provider"] == "mpeg-gitlab":
                # The live GitLab cannot be read by the public CI; verified GitLab facts come from a public snapshot.
                errs.append(f"{where}: MPEG GitLab evidence cannot be 'verified' from the public repository; "
                            "cite the public ISO/IEC snapshot (provider iso) or use 'claimed'")
            if re.search(r"(token|private_token|password|secret)=", ev["url"], re.I):
                errs.append(f"{where}: URL looks like it carries a credential")
    for i in by_id:
        if i not in seen:
            errs.append(f"implementations: register entry {i} ({by_id[i]['identifier']}) has no evidence entry")
    rids = [r["id"] for r in repos["repositories"]]
    for r in set(rids):
        if rids.count(r) > 1:
            errs.append(f"repositories: duplicate id {r}")
    for r in repos["repositories"]:
        if r["host"] == "mpeg-gitlab" and r["access"] != "mpeg-account":
            errs.append(f"repositories: {r['id']}: MPEG GitLab locations require an MPEG account")
        if r["host"] == "mpeg-gitlab" and r["audit"]["status"] == "verified":
            errs.append(f"repositories: {r['id']}: the live MPEG GitLab cannot be 'verified' from the public repository")
    for e in reg["extensions"]:
        if e["publication"]["eligibility"] != "public":
            errs.append(f"register entry {e['id']} is not public; the environment views refuse it")
    return errs


def validate_khronos(reg, kh, schema_dir):
    """registry/khronos.yaml against its schema and the register (submission PR numbers and identifiers)."""
    if kh is None:
        return []
    v = jsonschema.Draft202012Validator(load_json(schema_dir / "khronos.schema.json"))
    errs = [f"registry/khronos.yaml: {'/'.join(map(str, e.path)) or '<root>'}: {e.message}"
            for e in sorted(v.iter_errors(kh), key=lambda x: list(x.path))]
    if errs:
        return errs
    by_ident = {}
    for e in reg["extensions"]:
        if e["entry_kind"] == "extension":
            by_ident[e["identifier"]] = e
    for sub in kh["submissions"]:
        for ident in sub["extensions"]:
            e = by_ident.get(ident)
            if e is None:
                errs.append(f"registry/khronos.yaml: submission {sub['id']}: {ident} is not in the public register")
            elif (e.get("community") or {}).get("pr") != sub["pr"]:
                errs.append(f"registry/khronos.yaml: submission {sub['id']}: register entry {e['id']} ({ident}) "
                            f"does not record community.pr {sub['pr']}")
    return errs


def load_json(p):
    import json
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ views
def ev_row(ev, base):
    url = ev["url"]
    return (f"| {CATEGORY_LABEL[ev['category']]} | {PROVIDER_LABEL[ev['provider']]} | "
            f"[{cell(ev['name'])}]({url}) | {cell(ev['version'])} | {STATUS_LABEL[ev['status']]} | "
            f"{cell(ev['edition'])} | {cell(ev['source'])}{(' — ' + cell(ev['notes'])) if ev.get('notes') else ''} | {ev['verified']} |")


EV_HEAD = ["| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |",
           "|---|---|---|---|---|---|---|---|"]


STAGE_BASIS_PENDING = ("grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission")


def stage_basis(lc):
    """How the recorded stage is justified. A grandfathering record without a WG 3 decision reference is shown as
    pending: it never reads as an approval (tools/lifecycle.py treats it as provisional)."""
    g = lc.get("grandfathered") or {}
    if g.get("reason") and not g.get("decision"):
        return STAGE_BASIS_PENDING
    if g.get("reason"):
        return f"grandfathered ({cell(g.get('decision'))})"
    return "requirements recorded in the register"


def extension_view(e, imp, today, root=ROOT):
    lc = e.get("lifecycle") or {}
    kl = e.get("khronos_legacy") or {}
    com = e.get("community") or {}
    iso = e["iso"]
    src = e.get("source") or {}
    folder = None
    if src.get("repo") and src.get("path"):
        folder = src["path"].rsplit("/", 1)[-1]
    has_pkg = folder and (root / folder / "README.md").exists()
    title = display_name(e)
    out = [f"# {title}", "",
           f"Generated {today} by `tools/environment.py` from the public register "
           "(proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.", ""]
    summ = (e.get("summary") or {}).get("text")
    if summ:
        out += [summ, ""]
    blocked = lc.get("blocked") or None
    out += ["## At a glance", "",
            "| Item | Value |", "|---|---|",
            f"| Register entry | {e['id']} ({e['entry_kind']}{', feature group ' + e['feature_group'] if e.get('feature_group') else ''}) |",
            f"| Edition | {EDITIONS.get(str(e['edition']), e['edition'])} |",
            f"| ISO/IEC document | {cell(iso.get('document'))} |",
            f"| ISO stage | {cell(iso.get('stage'))} |",
            f"| Clauses | {cell(iso.get('clauses'))} |",
            f"| Khronos | {khronos_cell(e)} |",
            ""]
    out += ["## Specification and schema", ""]
    if has_pkg:
        out.append(f"- Public extension package in this repository: [{folder}/](../../{folder}/)")
    for ev in imp["evidence"]:
        if ev["category"] in ("schema", "example") and ev["status"] in ("verified", "in-review", "claimed"):
            out.append(f"- {CATEGORY_LABEL[ev['category']]}: [{ev['name']}]({ev['url']}) ({ev['version']}; {ev['source']})")
        elif ev["category"] in ("schema", "example") and ev["status"] == "not-found":
            out.append(f"- {CATEGORY_LABEL[ev['category']]}: none found in [{ev['name']}]({ev['url']}) "
                       f"(checked {ev.get('verified') or 'date not recorded'})")
    if not has_pkg and not any(ev["category"] in ("schema", "example") for ev in imp["evidence"]):
        out.append("- No public schema location recorded.")
    out += ["", "## Khronos registration", ""]
    if kl.get("pr"):
        out.append(f"- Earlier pull request: [KhronosGroup/glTF#{kl['pr']}]({LEGACY_PR.format(kl['pr'])}) — {cell(kl.get('pr_state'))}")
        if kl.get("disposition"):
            out.append(f"- Disposition: {kl['disposition']}")
    else:
        out.append("- No earlier KhronosGroup/glTF pull request.")
    if com.get("pr"):
        sub = lc.get("submission") or {}
        state = f" — {sub['review_state'].replace('-', ' ')}" if sub.get("review_state") else ""
        out.append(f"- glTF-Community pull request: [#{com['pr']}]({COMMUNITY_PR.format(com['pr'])}){state}")
        if sub.get("requested_changes"):
            # Only a formal "changes requested" review is labelled as requested changes; other review comments
            # (suggestions, questions) are not.
            label = "Requested changes" if sub.get("review_state") == "changes-requested" else "Review comments"
            out.append(f"- {label}: {cell(sub['requested_changes'])}")
        if sub.get("next_action"):
            out.append(f"- Next action: {cell(sub['next_action'])}")
    elif com.get("path"):
        out.append(f"- Planned glTF-Community location: `{com['path']}` (not yet submitted)")
    if blocked and blocked.get("refs"):
        for r in blocked["refs"]:
            out.append(f"- Blocker: {r}")
    out += ["- Procedure: [docs/khronos-submission.md](../khronos-submission.md)", ""]
    d = deliverables(imp)
    out += ["## Required MPEG deliverables", "",
            "Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; "
            "external implementations are listed separately below. " + CONSEQUENCE, "", VERIFIED_MEANING, "",
            "| Deliverable | Due | Status | Evidence |", "|---|---|---|---|"]
    for cat, label, due in DELIVERABLES:
        st, evs = d[cat]
        refs = "; ".join(f"[{ev['name']} {ev['version']}]({ev['url']})" for ev in evs if ev["status"] in ("verified", "in-review", "claimed")) or "—"
        out.append(f"| {label} | {due} | {STATUS_LABEL[st]} | {refs} |")
    off = [ev for ev in imp["evidence"] if ev["category"] in OFFICIAL_CATEGORIES]
    out += ["", "### MPEG reference software and conformance evidence", ""]
    out += (EV_HEAD + [ev_row(ev, "../") for ev in off]) if off else ["No evidence recorded."]
    ext = external(imp)
    out += ["", "## External implementation experience", "",
            "Independent implementations, content, authoring tools and demonstrations. They are useful implementation "
            "experience; they are **not** MPEG reference software and **not** proof of conformance.", ""]
    out += (EV_HEAD + [ev_row(ev, "../") for ev in ext]) if ext else ["None recorded."]
    gaps = list(imp.get("gaps") or []) + list(e.get("open_issues") or [])
    out += ["", "## Known gaps and issues", ""]
    out += [f"- {g}" for g in gaps] if gaps else ["None recorded."]
    out += ["", "## Process status", "",
            "How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).", "",
            "| Item | Value |", "|---|---|",
            f"| Lifecycle stage | {cell(lc.get('stage'))} |",
            f"| Basis of the recorded stage | {stage_basis(lc)} |",
            f"| Khronos state | {cell(lc.get('khronos'))} |",
            f"| Blocked by | {cell((blocked or {}).get('reason_class')) if blocked else 'not blocked'} |"]
    out += [""] + issue_links.extension_section(e["identifier"], migration_issues(root).get(e["id"]))
    out += ["Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)", ""]
    return "\n".join(out)


def migration_issues(root):
    """{register entry id: migration issue number} from registry/contributors.yaml (empty if absent)."""
    p = root / "registry/contributors.yaml"
    if not p.exists():
        return {}
    doc = load(p) or {}
    return {n: pkg["issue"] for pkg in doc.get("packages", []) if pkg.get("issue")
            for n in pkg.get("register_entries", [])}


def schema_link(imp):
    evs = [ev for ev in imp["evidence"] if ev["category"] == "schema" and ev["status"] == "verified"]
    if not evs:
        return "—"
    return "; ".join(f"[{'ISO/IEC' if ev['provider'] == 'iso' else PROVIDER_LABEL[ev['provider']]} {cell(ev['version'])}]({ev['url']})"
                     for ev in evs[:2])


def khronos_cell(e):
    lc = e.get("lifecycle") or {}
    kl = e.get("khronos_legacy") or {}
    state = KHRONOS_LABEL.get(lc.get("khronos"), cell(lc.get("khronos")))
    com = e.get("community") or {}
    if com.get("pr"):
        state += f" ([glTF-Community #{com['pr']}]({COMMUNITY_PR.format(com['pr'])}))"
    elif kl.get("pr"):
        state += f" ([#{kl['pr']}]({LEGACY_PR.format(kl['pr'])}))"
    return state


def catalogue(reg, imps, prefix):
    """What each extension does and where to find its specification, schema and Khronos record."""
    by_id = {i["id"]: i for i in imps["entries"]}
    out = []
    for ed in sorted({str(e["edition"]) for e in reg["extensions"]}):
        es = [e for e in reg["extensions"] if str(e["edition"]) == ed]
        out += [f"### {EDITIONS.get(ed, ed)}", "",
                "| Extension | What it does | Specification | Published schema | Khronos |", "|---|---|---|---|---|"]
        for e in es:
            summ = (e.get("summary") or {}).get("text") or "—"
            out.append(f"| [{cell(display_name(e))}]({prefix}{view_file(e)}) | {cell(summ)} | {cell(e['iso'].get('document'))} | "
                       f"{schema_link(by_id[e['id']])} | {khronos_cell(e)} |")
        out.append("")
    return "\n".join(out).rstrip()


def extensions_index(reg, imps, today):
    by_id = {i["id"]: i for i in imps["entries"]}
    out = ["# Extension catalogue", "",
           f"Generated {today} by `tools/environment.py` from the public register. Each name opens the extension page: "
           "specification, schema, Khronos registration, ISO/IEC 23090-24 deliverables, implementations and known gaps.", "",
           "Related views: [missing deliverables](../gaps.md) · [Khronos registration and discussions](../khronos-status.md) · "
           "[implementations, tools and demonstrations](../implementations.md)", "",
           "## What each extension does", "",
           catalogue(reg, imps, ""), "",
           "## Deliverable status", "",
           register_table(reg, by_id, base="", prefix=""), ""]
    return "\n".join(out)


MISSING = ("not-found", "unknown", "claimed")


def gaps_page(reg, imps, today):
    """Which ISO/IEC 23090-24 deliverables are missing or unverified, per extension and per deliverable."""
    by_id = {i["id"]: i for i in imps["entries"]}
    rows, per_cat = [], {c: [] for c, _, _ in DELIVERABLES}
    for e in reg["extensions"]:
        d = deliverables(by_id[e["id"]])
        miss = [c for c, _, _ in DELIVERABLES if d[c][0] in MISSING]
        for c in miss:
            per_cat[c].append((e, d[c][0]))
        if miss:
            rows.append(f"| [{cell(display_name(e))}](extensions/{view_file(e)}) | " +
                        " | ".join(("**" + STATUS_LABEL[d[c][0]] + "**") if d[c][0] in MISSING else STATUS_LABEL[d[c][0]]
                                   for c, _, _ in DELIVERABLES) + f" | {len(miss)} |")
    out = ["# Missing deliverables", "",
           f"Generated {today} by `tools/environment.py` from [registry/implementations.yaml](../registry/implementations.yaml).", "",
           "WG 3 N1771 (clause 3.1) expects example content within one MPEG meeting and a reference implementation within "
           "two meetings of a technology being added; conformance software needs validation rules with unit tests "
           "(clause 2.8). This page lists where public evidence of those deliverables is missing. *not found* means the "
           "public ISO/IEC snapshot was checked and has nothing for the extension; *unknown* means no public source was "
           "available (the live MPEG GitLab may contain later work); *claimed* means stated but not verified.", "",
           f"{len(rows)} of {len(reg['extensions'])} register entries have at least one missing or unverified deliverable.", "",
           "## By extension", "",
           "| Extension | Example | Reference SW | Validator | Test assets | Missing |", "|---|---|---|---|---|---|"] + rows
    out += ["", "## By deliverable", ""]
    for c, label, due in DELIVERABLES:
        items = per_cat[c]
        out.append(f"- **{label}** (due {due}): " + (", ".join(f"[{display_name(e)}](extensions/{view_file(e)}) ({STATUS_LABEL[st]})"
                                                              for e, st in items) if items else "none missing") )
    out += ["", "## Help close a gap", "",
            f"- Add evidence that already exists: [implementation evidence form]({ISSUE_NEW.format('12-implementation-evidence.yml')})",
            f"- Propose the test scenario an implementation should process: [test scenario form]({ISSUE_NEW.format('11-test-scenario.yml')})",
            "- Contribute reference software, validator rules or assets in MPEG GitLab: [docs/part24.md](part24.md)", ""]
    return "\n".join(out)


KHRONOS_LABEL = {"none": "not registered", "legacy-open": "earlier PR open", "legacy-merged": "earlier PR merged",
                 "candidate": "candidate prepared", "ready": "ready to submit", "submitted": "submitted, in review",
                 "changes-requested": "in review (changes requested)", "merged": "hosted by Khronos",
                 "registered": "registered"}
GUIDANCE_LABEL = {"resolved": "resolved", "under-review": "under review", "pending": "pending with Khronos",
                  "under-discussion": "under discussion"}
REVIEW_LABEL = {"open": "open", "response-prepared": "response prepared", "addressed": "addressed",
                "declined": "declined"}
REVIEW_KIND_LABEL = {"suggestion": "suggestion", "question": "question",
                     "change-request": "formal change request"}


def khronos_summary(kh):
    """Programme-level Khronos state from registry/khronos.yaml (prefix, submissions, guidance, timeline)."""
    if not kh:
        return []
    pf = kh["prefix"]
    out = ["## At a glance", "",
           f"Record: [registry/khronos.yaml](../registry/khronos.yaml), verified {kh['verified']}.", "",
           f"- **Prefix `{pf['name']}_`:** {pf['state']}" + (f" on {pf['date']}" if pf.get("date") else "") +
           f" ([KhronosGroup/glTF-Community pull request {pf['pr']}]({pf['url']}))."]
    for sub in kh["submissions"]:
        checks = ", ".join(f"{c['name']} {c['result']}" for c in sub.get("checks") or [])
        out.append(f"- **{cell(sub['title'])}:** [pull request {sub['pr']}]({sub['url']}), {sub['state']}, "
                   f"{sub['review_state'].replace('-', ' ')}; {cell(sub.get('scope'))}."
                   + (f" Checks at {cell(sub.get('checks_at'))}: {checks}." if checks else ""))
        for rv in sub.get("reviews") or []:
            out.append(f"    - Review comment {rv['date']} ([comment]({rv['url']})), {cell(rv['topic'])} "
                       f"({REVIEW_KIND_LABEL[rv['kind']]}): {cell(rv['comment'])} "
                       f"Status: {REVIEW_LABEL[rv['status']]}." + (f" {cell(rv['response'])}" if rv.get("response") else ""))
    tl = kh["timeline"]
    out.append(f"- **Migration deadline:** {tl['migration_deadline'] or 'none in force'}. {cell(tl.get('note'))}")
    out += ["", "## Guidance from Khronos", "",
            "Applies to every MPEG extension. Outcomes of the coordination are recorded as outcomes, not quotes; "
            "the public Khronos text replaces them once published.", "",
            "| Topic | Outcome | Status | Source | Note |", "|---|---|---|---|---|"]
    for g in kh["guidance"]:
        src = f"[link]({g['source']})" if g["source"].startswith("https://") else cell(g["source"])
        out.append(f"| {cell(g['topic'])} | {cell(g['outcome'])} | {GUIDANCE_LABEL[g['status']]} | {src} | {cell(g.get('note'))} |")
    out.append("")
    return out


def khronos_page(reg, today, kh=None):
    out = ["# Khronos registration and technical discussions", "",
           f"Generated {today} by `tools/environment.py` from the public register.", "",
           "MPEG extensions are glTF vendor extensions with the `MPEG_` prefix. The register follows each extension from "
           "the earlier pull requests to KhronosGroup/glTF to hosting in KhronosGroup/glTF-Community. The procedure is in "
           "[khronos-submission.md](khronos-submission.md).", ""]
    out += khronos_summary(kh)
    out += ["## Where the discussions are", "",
           f"- MPEG prefix registration: [KhronosGroup/glTF-Community pull request 11]({COMMUNITY_PR.format(11)})",
           f"- First-edition migration: [KhronosGroup/glTF-Community pull request 14]({COMMUNITY_PR.format(14)})",
           "- Earlier extension pull requests: [KhronosGroup/glTF pull requests by MPEG](https://github.com/KhronosGroup/glTF/pulls?q=is%3Apr+MPEG_)",
           f"- Questions and proposals about MPEG extensions: [issues in this repository]({REPO_URL}/issues)",
           "- glTF core questions that affect MPEG extensions: [KhronosGroup/glTF issues](https://github.com/KhronosGroup/glTF/issues)", "",
           "## Status per extension", "",
           "| Extension | Khronos | Earlier pull request | glTF-Community | Waiting for |", "|---|---|---|---|---|"]
    for e in reg["extensions"]:
        lc = e.get("lifecycle") or {}
        kl = e.get("khronos_legacy") or {}
        com = e.get("community") or {}
        pr = f"[#{kl['pr']}]({LEGACY_PR.format(kl['pr'])}) {cell((kl.get('pr_state') or '').split(' (')[0])}" if kl.get("pr") else "—"
        cpr = (f"[#{com['pr']}]({COMMUNITY_PR.format(com['pr'])})" if com.get("pr") else
               (f"`{com['path']}` (not yet submitted)" if com.get("path") else "—"))
        blk = (lc.get("blocked") or {})
        wait = "; ".join(cell(r) for r in (blk.get("refs") or [])[:2]) if blk else "—"
        out.append(f"| [{cell(display_name(e))}](extensions/{view_file(e)}) | {KHRONOS_LABEL.get(lc.get('khronos'), cell(lc.get('khronos')))} | "
                   f"{pr} | {cpr} | {wait or '—'} |")
    out.append("")
    return "\n".join(out)


def register_table(reg, by_id, base, prefix):
    """Compact register table. prefix: path from the page to docs/extensions/."""
    rows = ["| Extension | Edition | ISO stage | Khronos | Example | Reference SW | Validator | Test assets | External impl. |",
            "|---|---|---|---|---|---|---|---|---|"]
    for e in reg["extensions"]:
        imp = by_id[e["id"]]
        d = deliverables(imp)
        ext = external(imp)
        ext_s = best([x for x in ext if x["category"] == "external-implementation"]) if ext else "unknown"
        lc = e.get("lifecycle") or {}
        stage = (e["iso"].get("stage") or "").split(" (")[0]
        rows.append(f"| [{cell(display_name(e))}]({prefix}{view_file(e)}) | {EDITIONS.get(str(e['edition']), e['edition'])} | "
                    f"{cell(stage)} | {cell(lc.get('khronos'))} | " +
                    " | ".join(STATUS_LABEL[d[c][0]] for c, _, _ in DELIVERABLES) + f" | {STATUS_LABEL[ext_s]} |")
    return "\n".join(rows)


def implementations_page(reg, imps, today):
    by_id = {i["id"]: i for i in imps["entries"]}
    out = ["# Implementations, tools and demonstrations", "",
           f"Generated {today} by `tools/environment.py` from [registry/implementations.yaml](../registry/implementations.yaml).", "",
           "Two kinds of evidence are kept apart:", "",
           "- **MPEG deliverables**: ISO/IEC 23090-24 reference software, conformance software (glTF validator) and test "
           "assets, and the ISO/IEC 23090-14 schemas and examples. Live development happens in MPEG GitLab (MPEG account); "
           "the public evidence below comes from the ISO/IEC electronic inserts and MPEGGroup on GitHub.",
           "- **External implementation experience**: for example the 5G-MAG Reference Tools. Useful evidence that the "
           "specification can be implemented; not MPEG reference software and not proof of conformance.", "",
           "Status values: *verified* (seen in a public artifact at the stated version), *in review* (open pull request), "
           "*claimed, not verified* (stated in documentation only), *not found* (the artifact was checked and the "
           "identifier is absent), *unknown* (no accessible source, or the source has not been analysed yet; for example "
           "the live MPEG GitLab or the 1st-edition asset snapshot).", "", VERIFIED_MEANING, "",
           "## Coverage of required MPEG deliverables", "",
           register_table(reg, by_id, base="", prefix="extensions/"), "",
           "## External implementation experience by extension", "",
           "| Extension | Component | Provider | Version | Status | Role |", "|---|---|---|---|---|---|"]
    n = 0
    for e in reg["extensions"]:
        for ev in external(by_id[e["id"]]):
            n += 1
            out.append(f"| [{cell(display_name(e))}](extensions/{view_file(e)}) | [{cell(ev['name'])}]({ev['url']}) | "
                       f"{PROVIDER_LABEL[ev['provider']]} | {cell(ev['version'])} | {STATUS_LABEL[ev['status']]} | {CATEGORY_LABEL[ev['category']]} |")
    if not n:
        out.append("| — | none recorded | | | | |")
    out += ["", "Use the [implementation evidence form](" + ISSUE_NEW.format("12-implementation-evidence.yml") +
            ") to add or correct an entry.", ""]
    return "\n".join(out)


def repositories_table(repos, base):
    out = []
    for host in HOST_ORDER:
        rs = [r for r in repos["repositories"] if r["host"] == host]
        if not rs:
            continue
        out += [f"**{HOST_LABEL[host]}**", "", "| Location | Part | Role | Responsible | Audit |", "|---|---|---|---|---|"]
        for r in rs:
            parts = ", ".join("23090-" + p for p in r["parts"])
            snap = ""
            if r.get("public_snapshots"):
                snap = " Public snapshot: " + ", ".join(f"[{s['version']}]({s['url']})" for s in r["public_snapshots"]) + "."
            out.append(f"| [{cell(r['name'])}]({r['url']}) | {parts} | {cell(r['role'])}{snap} | {cell(r['responsible'])} | "
                       f"{r['audit']['status']} ({r['audit']['date']}) |")
        out.append("")
    return "\n".join(out).rstrip()


def repositories_page(repos, today):
    out = ["# Repository locations and responsibilities", "",
           f"Generated {today} by `tools/environment.py` from [registry/repositories.yaml](../registry/repositories.yaml).", "",
           "Each location keeps its own authoritative content; this page only says where things are and who is "
           "responsible. *not-audited* means the location was not accessible to the maintainers of the inventory; "
           "*partial* means facts were verified from a public ISO/IEC snapshot, not from the live repository.", "",
           repositories_table(repos, "../"), "",
           "## Audit details", "", "| Location | Method |", "|---|---|"]
    for r in repos["repositories"]:
        out.append(f"| {cell(r['name'])} | {cell(r['audit']['method'])} |")
    out.append("")
    return "\n".join(out)


KIND_ORDER = ("MPEG deliverable (ISO/IEC)", "MPEG GitLab", "MPEG repository (in review)", "MPEG repository",
              "Khronos", "External experience")


def kind_label(ev):
    """README label of an evidence item: decided by provider and category together (never by category alone)."""
    if ev["category"] in EXTERNAL_CATEGORIES or ev["provider"] not in SPEC_PROVIDERS:
        return "External experience"
    if ev["provider"] == "iso":
        return "MPEG deliverable (ISO/IEC)"
    if ev["provider"] == "mpeg-gitlab":
        return "MPEG GitLab"
    if ev["provider"] == "mpeg-github":
        return "MPEG repository (in review)" if ev["status"] == "in-review" else "MPEG repository"
    return "Khronos"


def common_url(urls):
    """One link for a group of evidence items: the URL itself, or the deepest common folder of all URLs."""
    urls = sorted(urls)
    if len(urls) == 1:
        return urls[0]
    prefix = urls[0]
    for u in urls[1:]:
        while not u.startswith(prefix):
            prefix = prefix[:-1]
    folder = prefix[: prefix.rfind("/") + 1]
    return folder.replace("/blob/", "/tree/", 1) if folder.startswith("https://github.com/") else folder


def readme_blocks(reg, imps, repos, today):
    by_id = {i["id"]: i for i in imps["entries"]}
    reg_block = [f"Generated {today} from the public register and [registry/implementations.yaml](registry/implementations.yaml). "
                 "Each name opens the extension view. Full lifecycle dashboard: [docs/dashboard.md](docs/dashboard.md); "
                 "interactive view: [site/](site/index.html).", "",
                 register_table(reg, by_id, base="", prefix="docs/extensions/")]
    impl, urls, sts = {}, {}, {}
    for e in reg["extensions"]:
        for ev in by_id[e["id"]]["evidence"]:
            if ev["status"] in ("verified", "in-review"):
                key = (kind_label(ev), ev["provider"], ev["name"], ev["version"])
                impl.setdefault(key, set()).add(e["identifier"])
                urls.setdefault(key, set()).add(ev["url"])
                sts.setdefault(key, set()).add(ev["status"])
    order = list(KIND_ORDER)
    rows = ["| Kind | Provider | Implementation or resource | Version | Status | Extensions |", "|---|---|---|---|---|---|"]
    for key, ids in sorted(impl.items(), key=lambda k: (order.index(k[0][0]), k[0][1], k[0][2])):
        kind, prov, name, ver = key
        st = ", ".join(STATUS_LABEL[x] for x in STATUS_ORDER if x in sts[key])
        rows.append(f"| {kind} | {PROVIDER_LABEL[prov]} | [{cell(name)}]({common_url(urls[key])}) | {cell(ver)} | {st} | {len(ids)} |")
    impl_block = [f"Generated {today}. Per-extension details: [docs/implementations.md](docs/implementations.md). "
                  "Only ISO/IEC deliverables are MPEG deliverables; an MPEG repository pull request is work in review, "
                  "and external experience is never reference software or proof of conformance. "
                  + VERIFIED_MEANING, ""] + rows
    return {"REGISTER": "\n".join(reg_block),
            "IMPLEMENTATIONS": "\n".join(impl_block),
            "REPOSITORIES": f"Generated {today} from [registry/repositories.yaml](registry/repositories.yaml); details "
                            "and audit methods: [docs/repositories.md](docs/repositories.md).\n\n" + repositories_table(repos, "")}


def replace_blocks(text, blocks):
    for name, body in blocks.items():
        b, e = MARK.format("BEGIN", name), MARK.format("END", name)
        if text.count(b) != 1 or text.count(e) != 1:
            raise EnvError(f"README.md: markers for {name} missing or duplicated")
        text = text[: text.index(b) + len(b)] + "\n" + body + "\n" + text[text.index(e):]
    return text


def outputs(root, today):
    reg = load(root / "registry/extensions.yaml")
    imps = load(root / "registry/implementations.yaml")
    repos = load(root / "registry/repositories.yaml")
    kh = load(root / "registry/khronos.yaml") if (root / "registry/khronos.yaml").exists() else None
    errs = validate(reg, imps, repos, root / "registry/schema") + validate_khronos(reg, kh, root / "registry/schema")
    if errs:
        raise EnvError("\n".join(errs))
    by_id = {i["id"]: i for i in imps["entries"]}
    files = {}
    for e in reg["extensions"]:
        files[f"docs/extensions/{view_file(e)}"] = extension_view(e, by_id[e["id"]], today, root)
    files["docs/extensions/README.md"] = extensions_index(reg, imps, today)
    files["docs/implementations.md"] = implementations_page(reg, imps, today)
    files["docs/gaps.md"] = gaps_page(reg, imps, today)
    files["docs/khronos-status.md"] = khronos_page(reg, today, kh)
    files["docs/repositories.md"] = repositories_page(repos, today)
    files = {p: SPDX_MD + t for p, t in files.items()}
    files["README.md"] = replace_blocks((root / "README.md").read_text(encoding="utf-8"), readme_blocks(reg, imps, repos, today))
    files = {p: (t if t.endswith("\n") else t + "\n") for p, t in files.items()}
    return files, reg, imps


def is_generated(text):
    """True for a view written by this tool (SPDX header, then a 'Generated ... by `tools/environment.py`' line)."""
    return text.startswith(SPDX_MD) and re.search(r"(?m)^Generated \d{4}-\d{2}-\d{2} by `tools/environment\.py`", text) is not None


def strip_dates(s):
    return re.sub(r"Generated \d{4}-\d{2}-\d{2}", "Generated DATE", s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--today")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--show", type=int, metavar="ID")
    a = ap.parse_args(argv)
    today = a.today or dt.date.today().isoformat()
    try:
        files, reg, imps = outputs(a.root, today)
    except EnvError as ex:
        for line in str(ex).splitlines():
            print(f"ERROR {line}")
        return 1
    if a.show is not None:
        imp = next((i for i in imps["entries"] if i["id"] == a.show), None)
        if imp is None:
            print(f"ERROR no register entry {a.show}")
            return 2
        for cat, label, _ in DELIVERABLES:
            print(f"{label:34s} {STATUS_LABEL[deliverables(imp)[cat][0]]}")
        print(f"{'External implementation experience':34s} {len(external(imp))} item(s)")
        return 0
    gen = {f"docs/extensions/{view_file(e)}" for e in reg["extensions"]} | {"docs/extensions/README.md"}
    orphans = sorted(str(p.relative_to(a.root)).replace("\\", "/") for p in (a.root / "docs/extensions").glob("*.md")
                     if str(p.relative_to(a.root)).replace("\\", "/") not in gen) if (a.root / "docs/extensions").exists() else []
    if a.check:
        stale = [p for p, t in files.items()
                 if not (a.root / p).exists() or strip_dates((a.root / p).read_text(encoding="utf-8")) != strip_dates(t)]
        for p in stale:
            print(f"ERROR {p} is stale; run python -I tools/environment.py")
        for p in orphans:
            print(f"ERROR {p} is not generated from the register; remove it")
        print(f"environment: {len(reg['extensions'])} entries, {len(stale)} stale, {len(orphans)} orphan file(s)")
        return 1 if stale or orphans else 0
    for p, t in files.items():
        dest = a.root / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(t, encoding="utf-8", newline="\n")
    kept = []
    for p in orphans:
        if is_generated((a.root / p).read_text(encoding="utf-8")):
            (a.root / p).unlink()
        else:
            kept.append(p)
            print(f"ERROR {p} is in a generated folder but was not written by tools/environment.py; move it elsewhere")
    if kept:
        return 1
    print(f"environment: {len(files)} file(s) written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
