#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Walk-through of the contributor environment with four cases (read-only; changes nothing).

  python -I tools/environment_demo.py

Cases:
  1 a mature extension                        (MPEG_media)
  2 an extension waiting for Khronos registration (MPEG_node_avatar)
  3 an extension with missing implementation evidence (MPEG_gaussian_splatting_transport)
  4 a new extension proposal                   (simulated in memory; nothing is written)
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import environment as env  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def show(e, imp):
    lc = e.get("lifecycle") or {}
    blocked = lc.get("blocked") or {}
    print(f"  Identifier        {e['identifier']}  (register entry {e['id']}; view docs/extensions/{env.view_file(e)})")
    print(f"  ISO/IEC           {e['iso']['document']}; stage: {e['iso']['stage']}")
    print(f"  Lifecycle         {lc.get('stage')}; Khronos: {lc.get('khronos')}"
          + (f"; blocked: {blocked.get('reason_class')}" if blocked else ""))
    for r in (blocked.get("refs") or [])[:2]:
        print(f"                    - {r}")
    print("  Required MPEG deliverables (only ISO/IEC deliverables and MPEG repositories count):")
    for cat, label, due in env.DELIVERABLES:
        st, evs = env.deliverables(imp)[cat]
        ref = next((f"{x['name']} {x['version']}" for x in evs if x["status"] == st), "-")
        print(f"    {label:34s} {env.STATUS_LABEL[st]:22s} {ref}")
    ext = env.external(imp)
    ver = sum(1 for x in ext if x["status"] == "verified")
    print(f"  External implementation experience: {len(ext)} item(s), {ver} verified in code "
          f"(not reference software, not conformance)")
    for g in (imp.get("gaps") or [])[:3]:
        print(f"  Gap               {g}")


def main():
    reg = env.load(ROOT / "registry/extensions.yaml")
    imps = env.load(ROOT / "registry/implementations.yaml")
    repos = env.load(ROOT / "registry/repositories.yaml")
    errs = env.validate(reg, imps, repos, ROOT / "registry/schema")
    print(f"Sources valid: {not errs} ({len(reg['extensions'])} register entries, "
          f"{sum(len(i['evidence']) for i in imps['entries'])} evidence items, {len(repos['repositories'])} locations)\n")
    by_id = {e["id"]: e for e in reg["extensions"]}
    imp_by = {i["id"]: i for i in imps["entries"]}
    cases = [(4, "1 Mature extension",
              "Published since the 1st edition; schema, example, reference software and validator verified in the "
              "public ISO/IEC snapshots; Khronos: merged in the legacy vendor folder, migration waits for the prefix."),
             (14, "2 Waiting for Khronos registration",
              "Published in the 2nd edition; earlier KhronosGroup/glTF pull request open; the glTF-Community "
              "submission waits for the MPEG prefix registration (external dependency)."),
             (17, "3 Missing implementation evidence",
              "Amd 1 extension: schema published, but no reference software, validator rule or test asset found in "
              "the public snapshots, and no external implementation. The register shows the gap; WG 3 decides.")]
    for i, title, why in cases:
        print("=" * 100)
        print(f"Case {title}\n  {why}")
        show(by_id[i], imp_by[i])
        print()
    print("=" * 100)
    print("Case 4 New extension proposal (simulated; nothing is written)")
    print("  1 Contributor opens 'Technology proposal' and 'Test scenario' (N1771 template) issues and brings an")
    print("    MPEG input contribution. 2 A maintainer adds a register entry when WG 3 accepts it into the TuC.")
    prop = {"id": 900, "identifier": "MPEG_example_proposal", "evidence": [], "gaps": []}
    print("  Deliverables at proposal time:")
    for cat, label, due in env.DELIVERABLES:
        print(f"    {label:34s} {env.STATUS_LABEL[env.deliverables(prop)[cat][0]]:22s} due {due}")
    trial = copy.deepcopy(imps)
    trial["entries"][0]["evidence"].append(dict(
        category="reference-software", provider="other", status="verified", name="Independent player", version="v0.1",
        edition="draft", url="https://example.org/player", source="demo", verified="2026-12-11"))
    refused = [e for e in env.validate(reg, trial, repos, ROOT / "registry/schema") if "cannot be MPEG reference software" in e]
    print(f"  Guard: recording an independent implementation as reference software is refused: {bool(refused)}")
    if refused:
        print(f"    {refused[0]}")
    trial = copy.deepcopy(imps)
    trial["entries"][0]["evidence"].append(dict(
        category="external-implementation", provider="other", status="verified", name="Independent player", version="v0.1",
        edition="draft", url="https://example.org/player", source="demo", verified="2026-12-11"))
    ok = not env.validate(reg, trial, repos, ROOT / "registry/schema")
    prop["evidence"].append(trial["entries"][0]["evidence"][-1])
    d = env.deliverables(prop)["reference-software"][0]
    print(f"  Recorded as external implementation instead: accepted={ok}; the proposal's reference-software "
          f"deliverable stays '{env.STATUS_LABEL[d]}'")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
