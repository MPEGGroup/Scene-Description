#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Lifecycle model of MPEG glTF extensions (docs/lifecycle.md).

  python -I tools/lifecycle.py check                      # consistency of every register entry
  python -I tools/lifecycle.py status [--json]            # stage, readiness and next-stage gaps
  python -I tools/lifecycle.py transition ID STAGE        # can entry ID move to STAGE? (read-only)

The tool never writes the register. A stage change is a human edit in a pull
request; this tool and the CI only check that the recorded checklist,
evidence and approvals allow it. Approvals are records of human decisions and
are never created by automation.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry/extensions.yaml"
MODEL = ROOT / "registry/lifecycle.yaml"

# registration_status (pre-existing register field) values compatible with each lifecycle khronos value
KHRONOS_VS_REGISTRATION = {
    "legacy-merged": {"published-legacy", "staged-migration"},
    "legacy-open": {"staged-new", "blocked", "in-development"},
    "candidate": {"staged-new", "staged-migration", "in-development", "blocked"},
    "ready": {"staged-new", "staged-migration"},
    "submitted": {"submitted"},
    "changes-requested": {"submitted", "blocked"},
    "merged": {"merged"},
    "none": {"not-started", "in-development", "superseded"},
}


def load(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


class Model:
    def __init__(self, doc):
        self.doc = doc
        self.stages = [s["id"] for s in doc["stages"]]
        self.terminal = [s["id"] for s in doc["terminal"]]
        self.by_id = {s["id"]: s for s in doc["stages"] + doc["terminal"]}
        self.checklist = doc["checklist"]
        self.approvals = doc["approvals"]
        self.dimensions = doc["dimensions"]

    def index(self, stage):
        return self.stages.index(stage) if stage in self.stages else None

    def all_stage_ids(self):
        return self.stages + self.terminal


def _grandfather_limit(lc, model):
    """Index of the last stage whose requirements a grandfathering record may cover: the entry's current
    stage. A record never covers requirements of a later stage (docs/lifecycle.md#checklists)."""
    i = model.index(lc.get("stage"))
    return -1 if i is None else i


def _grandfathered(lc, model, item_stage):
    """True if requirements of item_stage are covered by the record's before_stage."""
    g = lc.get("grandfathered") or {}
    if not isinstance(g, dict):
        return False
    before = g.get("before_stage")
    si, bi = model.index(item_stage), model.index(before) if before else None
    return bool(g.get("reason") and si is not None and bi is not None and si < bi and si <= _grandfather_limit(lc, model))


def _grandfathered_items(lc, model):
    """Explicitly grandfathered items, limited to requirements of stages up to the current stage."""
    g = lc.get("grandfathered") or {}
    if not isinstance(g, dict) or not g.get("reason") or not isinstance(g.get("items") or [], list):
        return set()
    allowed = set()
    for st in model.stages[: _grandfather_limit(lc, model) + 1]:
        req = model.by_id[st].get("requires") or {}
        allowed |= set(req.get("checklist", [])) | set(req.get("approvals", []))
    return set(g.get("items") or []) & allowed


RECORD = re.compile(r"\b(N\s?\d{3,5}|m\d{4,6}|MDS\s?\d{4,6})\b|ISO/IEC\s+\d|https://")


def valid_record(r):
    """An approval record must cite a document: WG 3 N-number, m-number, MDS number, ISO/IEC reference or URL."""
    return isinstance(r, str) and bool(RECORD.search(r))


def _gates_for(lc, stage_id):
    """Approval gates that count for the requirements of `stage_id`: valid record, and either not bound to a
    transition or bound to this stage (a decision to move back to stage X never counts for another stage)."""
    return {a.get("gate") for a in lc.get("approvals") or []
            if isinstance(a, dict) and valid_record(a.get("record")) and a.get("for_transition") in (None, stage_id)}


def _dotted(d, path):
    for k in path.split("."):
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


GRANDFATHERING_PENDING = ("grandfathering of earlier requirements has no WG 3 decision reference "
                          "(grandfathered.decision); the waived requirements do not count as approved")


def grandfathering_status(entry):
    """None (no grandfathering), 'decided' (WG 3 decision reference recorded) or 'pending'."""
    g = (entry.get("lifecycle") or {}).get("grandfathered")
    if not isinstance(g, dict) or not g.get("reason"):
        return None
    return "decided" if g.get("decision") else "pending"


def missing_for(entry, model, target, provisional_ok=False):
    """Requirements of `target` (cumulative over earlier stages) that the entry does not meet.
    Returns a list of (kind, key, text) tuples.

    A grandfathering record without a WG 3 decision reference is provisional: it justifies the stage the
    register records (provisional_ok=True, used by the consistency check), but it never satisfies the
    requirements of a new transition or a readiness claim. There the waived requirements are reported as
    missing, together with a 'governance' gap."""
    lc = entry.get("lifecycle") or {}
    out = []
    pending = grandfathering_status(entry) == "pending" and not provisional_ok
    if target in model.terminal:
        stages = [model.by_id[target]]
    else:
        stages = [model.by_id[s] for s in model.stages[: model.index(target) + 1]]
    done = {k for k, v in (lc.get("checklist") or {}).items() if isinstance(v, dict) and v.get("done") is True}
    explicit = set() if pending else _grandfathered_items(lc, model)
    if pending:
        out.append(("governance", "grandfathering-decision", GRANDFATHERING_PENDING))
    for st in stages:
        gates = _gates_for(lc, st["id"])
        req = st.get("requires") or {}
        legacy = False if pending else _grandfathered(lc, model, st["id"])
        for item in req.get("checklist", []):
            if item not in done and item not in explicit and not legacy:
                out.append(("checklist", item, model.checklist[item]["text"]))
        for gate in req.get("approvals", []):
            if gate not in gates and gate not in explicit and not legacy:
                out.append(("approval", gate, model.approvals[gate]["text"]))
        if st["id"] == target or target in model.terminal:
            # dimension and field conditions apply to the target stage itself (they describe its state)
            for dim, allowed in (req.get("dimensions") or {}).items():
                if lc.get(dim) not in allowed:
                    out.append(("dimension", dim, f"{dim} is {lc.get(dim)!r}; needs one of {', '.join(allowed)}"))
            for f in req.get("fields", []):
                v = _dotted(lc, f)
                if v is None and "." not in f:
                    v = entry.get(f)
                if v in (None, [], ""):
                    out.append(("field", f, f"{f} must be recorded"))
    return out


def next_stage(model, stage):
    i = model.index(stage)
    if i is None or i + 1 >= len(model.stages):
        return None
    return model.stages[i + 1]


def readiness(entry, model):
    """(state, next_stage, gaps) with state in blocked | ready | in-progress | complete."""
    lc = entry.get("lifecycle") or {}
    stage = lc.get("stage")
    if stage in model.terminal or stage == model.stages[-1]:
        return "complete", None, []
    nxt = next_stage(model, stage)
    gaps = missing_for(entry, model, nxt) if nxt else []
    if lc.get("blocked"):
        return "blocked", nxt, gaps
    non_approval = [g for g in gaps if g[0] != "approval"]
    return ("ready" if not non_approval else "in-progress"), nxt, gaps


def transition(entry, model, target):
    """Check whether `entry` may move to `target`. Returns (allowed, reasons)."""
    lc = entry.get("lifecycle") or {}
    cur = lc.get("stage")
    reasons = []
    if target not in model.all_stage_ids():
        return False, [f"unknown stage {target!r}"]
    if target == cur:
        return False, ["entry is already in this stage"]
    if cur in model.terminal:
        return False, [f"entry is in terminal stage {cur!r}"]
    if target in model.terminal:
        reasons += [g[2] for g in missing_for(entry, model, target)]
        return not reasons, reasons
    ci, ti = model.index(cur), model.index(target)
    if ci is None:
        return False, [f"current stage {cur!r} is unknown"]
    if ti < ci:
        gates = {a.get("gate") for a in lc.get("approvals") or []
                 if isinstance(a, dict) and valid_record(a.get("record")) and a.get("for_transition") == target}
        if not gates & {"wg3-stage", "wg3-tuc"}:
            reasons.append(f"moving back to {target!r} needs a recorded WG 3 decision (approval with for_transition: {target})")
        return not reasons, reasons
    if ti > ci + 1:
        reasons.append(f"stages cannot be skipped: next stage after {cur!r} is {model.stages[ci + 1]!r}")
    if lc.get("blocked"):
        b = lc["blocked"]
        reasons.append(f"entry is blocked ({b.get('reason_class')}): " + "; ".join(b.get("refs") or []))
    reasons += [g[2] for g in missing_for(entry, model, target)]
    return not reasons, reasons


def check_entry(entry, model, normative_doc=None):
    """Consistency problems of one register entry."""
    errs = []
    lc = entry.get("lifecycle")
    tag = f"entry {entry.get('id')} ({entry.get('identifier')})"
    if not lc:
        return [f"{tag}: lifecycle missing"]
    stage = lc.get("stage")
    if stage not in model.all_stage_ids():
        return [f"{tag}: unknown stage {stage!r}"]
    for dim, spec in model.dimensions.items():
        if lc.get(dim) not in spec["values"]:
            errs.append(f"{tag}: lifecycle.{dim} {lc.get(dim)!r} not in {spec['values']}")
    for k in (lc.get("checklist") or {}):
        if k not in model.checklist:
            errs.append(f"{tag}: unknown checklist item {k!r}")
        elif lc["checklist"][k].get("done") and not lc["checklist"][k].get("evidence"):
            errs.append(f"{tag}: checklist item {k!r} is done without evidence")
    for a in lc.get("approvals") or []:
        if a.get("gate") not in model.approvals:
            errs.append(f"{tag}: unknown approval gate {a.get('gate')!r}")
        if not valid_record(a.get("record")):
            errs.append(f"{tag}: approval {a.get('gate')!r} has no valid record reference (WG 3 N-number, m-number, "
                        "MDS number, ISO/IEC reference or https URL)")
        if a.get("for_transition") is not None and a.get("for_transition") not in model.all_stage_ids():
            errs.append(f"{tag}: approval {a.get('gate')!r} for_transition {a.get('for_transition')!r} unknown")
    keys = [(a.get("gate"), a.get("for_transition")) for a in lc.get("approvals") or [] if isinstance(a, dict)]
    for k in sorted({k for k in keys if keys.count(k) > 1}, key=str):
        errs.append(f"{tag}: duplicate approval for gate {k[0]!r}")
    g = lc.get("grandfathered")
    if g is not None and not isinstance(g, dict):
        return errs + [f"{tag}: grandfathered must be a mapping"]
    if g and not isinstance(g.get("items", []), list):
        errs.append(f"{tag}: grandfathered.items must be a list")
        g = {**g, "items": []}
    if g and not g.get("reason"):
        errs.append(f"{tag}: grandfathered without reason")
    for item in (g or {}).get("items") or []:
        if item not in model.checklist and item not in model.approvals:
            errs.append(f"{tag}: grandfathered item {item!r} unknown")
        elif item not in _grandfathered_items(lc, model):
            errs.append(f"{tag}: grandfathered item {item!r} belongs to a later stage than {stage!r}; "
                        "grandfathering never covers later stages")
    if g and g.get("before_stage"):
        bi = model.index(g["before_stage"])
        if bi is None:
            errs.append(f"{tag}: grandfathered.before_stage {g['before_stage']!r} unknown")
        elif model.index(stage) is not None and bi > model.index(stage) + 1:
            errs.append(f"{tag}: grandfathered.before_stage {g['before_stage']!r} is beyond the stage after {stage!r}")
    if lc.get("blocked"):
        b = lc["blocked"]
        if b.get("reason_class") not in model.doc["blocked_reasons"]:
            errs.append(f"{tag}: blocked.reason_class {b.get('reason_class')!r} unknown")
        if not b.get("refs"):
            errs.append(f"{tag}: blocked without references")
    # the recorded stage must be justified by the recorded checklist, evidence and approvals
    errs += [f"{tag}: stage {stage!r} not justified: {g_[2]}"
             for g_ in missing_for(entry, model, stage, provisional_ok=True)]
    # cross-field consistency with the pre-existing register fields
    iso_stage = str((entry.get("iso") or {}).get("stage") or "")
    if (lc.get("mpeg_approval") == "published") != iso_stage.startswith("published"):
        errs.append(f"{tag}: mpeg_approval {lc.get('mpeg_approval')!r} disagrees with iso.stage {iso_stage!r}")
    reg = entry.get("registration_status")
    allowed = KHRONOS_VS_REGISTRATION.get(lc.get("khronos"), set())
    if reg and reg not in allowed:
        errs.append(f"{tag}: khronos {lc.get('khronos')!r} disagrees with registration_status {reg!r}")
    community_pr = (entry.get("community") or {}).get("pr")
    if lc.get("khronos") in ("submitted", "changes-requested", "merged") and not community_pr:
        errs.append(f"{tag}: khronos {lc.get('khronos')!r} needs community.pr")
    legacy_state = str((entry.get("khronos_legacy") or {}).get("pr_state") or "")
    if lc.get("khronos") == "legacy-merged" and legacy_state != "merged":
        errs.append(f"{tag}: khronos 'legacy-merged' but khronos_legacy.pr_state is {legacy_state!r}")
    if lc.get("khronos") == "legacy-open" and not legacy_state.startswith("open"):
        errs.append(f"{tag}: khronos 'legacy-open' but khronos_legacy.pr_state is {legacy_state!r}")
    pub = (entry.get("publication") or {}).get("eligibility")
    if lc.get("publication") == "restricted" and pub == "public":
        errs.append(f"{tag}: lifecycle.publication 'restricted' in a public entry")
    if stage == "superseded" and not entry.get("superseded_by"):
        errs.append(f"{tag}: superseded without superseded_by")
    return errs


def check_requirement_refs(model_doc, requirements_doc):
    """Every 'source' cited by the lifecycle model must match a requirement id (prefix match on clause level)."""
    if not requirements_doc:
        return []
    ids = [r["id"] for r in requirements_doc.get("requirements", [])]
    errs = []
    cited = set()
    for sec in ("checklist", "approvals"):
        for k, v in model_doc.get(sec, {}).items():
            cited.update(v.get("source", []))
    for s in model_doc["stages"]:
        cited.update(s.get("source", []))
    for c in sorted(cited):
        if not any(i == c or i.startswith(c + "-") for i in ids):
            errs.append(f"lifecycle model cites {c!r}, which matches no requirement in registry/requirements.yaml")
    return errs


def check(doc, model):
    errs = []
    for e in doc["extensions"]:
        errs += check_entry(e, model)
    return errs


def status_rows(doc, model):
    rows = []
    for e in sorted(doc["extensions"], key=lambda x: x["id"]):
        st, nxt, gaps = readiness(e, model)
        rows.append({"id": e["id"], "identifier": e["identifier"], "stage": e["lifecycle"]["stage"],
                     "readiness": st, "next_stage": nxt,
                     "gaps": [{"kind": k, "key": key, "text": t} for k, key, t in gaps]})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", type=Path, default=REGISTRY)
    ap.add_argument("--model", type=Path, default=MODEL)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    s = sub.add_parser("status")
    s.add_argument("--json", action="store_true")
    t = sub.add_parser("transition")
    t.add_argument("id", type=int)
    t.add_argument("stage")
    a = ap.parse_args(argv)
    model = Model(load(a.model))
    doc = load(a.registry)
    if a.cmd == "check":
        errs = check(doc, model)
        req = ROOT / "registry/requirements.yaml"
        if a.model == MODEL and req.exists():
            errs += check_requirement_refs(model.doc, load(req))
        for x in errs:
            print(f"ERROR {x}")
        print(f"lifecycle: {len(doc['extensions'])} entries, {len(errs)} problems")
        return 1 if errs else 0
    if a.cmd == "status":
        rows = status_rows(doc, model)
        if a.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['id']:>3} {r['identifier']:<36} {r['stage']:<18} {r['readiness']:<12} -> {r['next_stage'] or '-'}"
                      f"  ({len(r['gaps'])} open)")
        return 0
    entry = next((e for e in doc["extensions"] if e["id"] == a.id), None)
    if entry is None:
        print(f"no entry {a.id} in the public register")
        return 2
    ok, reasons = transition(entry, model, a.stage)
    print(f"transition {a.id} {entry['lifecycle']['stage']} -> {a.stage}: {'ALLOWED' if ok else 'REFUSED'}")
    for r in reasons:
        print(f"  - {r}")
    if ok:
        print("  The change is made by a human edit of registry/extensions.yaml in a pull request.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
