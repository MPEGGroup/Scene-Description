#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Dependency checks over the register (N1835 3.6 consistency checks, 3.2 dependencies).

  python -I tools/deps_check.py [--json]

Rules:
- every dependency is a register identifier (MPEG_*) or a Khronos/EXT identifier (KHR_*, EXT_*);
- no self-dependency, no cycle among MPEG identifiers;
- no dependency on a superseded or withdrawn entry;
- an entry submitted to or hosted by Khronos (stage khronos-submitted or later) depends only on MPEG
  identifiers that are themselves at stage khronos-submitted or later (submission order,
  docs/khronos-submission.md §3);
- dependencies declared in an extension schema folder of this repository are not checked here
  (tools/mpeg_ext_validate.py checks packages).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lifecycle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXTERNAL = re.compile(r"^(KHR|EXT)_[A-Za-z0-9_]+$")


def check(doc, model):
    errs = []
    ext = {e["identifier"]: e for e in doc["extensions"] if e["entry_kind"] == "extension"}
    graph = {}
    for e in doc["extensions"]:
        tag = f"entry {e['id']} ({e['identifier']})"
        deps = e.get("dependencies") or []
        for d in deps:
            if d == e["identifier"] and e["entry_kind"] == "extension":
                errs.append(f"{tag}: depends on itself")
            elif d.startswith("MPEG_"):
                if d not in ext:
                    errs.append(f"{tag}: dependency {d} is not in the public register")
                    continue
                dl = ext[d]["lifecycle"]
                if dl["stage"] in ("superseded", "withdrawn"):
                    errs.append(f"{tag}: depends on {d}, which is {dl['stage']}")
                si, di = model.index(e["lifecycle"]["stage"]), model.index(dl["stage"])
                k = model.index("khronos-submitted")
                if si is not None and si >= k and (di is None or di < k):
                    errs.append(f"{tag}: at stage {e['lifecycle']['stage']} but depends on {d} at stage {dl['stage']} "
                                "(submit the dependency first)")
            elif not EXTERNAL.match(d):
                errs.append(f"{tag}: dependency {d!r} is neither an MPEG register identifier nor KHR_/EXT_")
        if e["entry_kind"] == "extension":
            graph[e["identifier"]] = [d for d in deps if d.startswith("MPEG_") and d in ext]
    # cycles (DFS)
    state = {}

    def visit(n, path):
        state[n] = 1
        for m in graph.get(n, []):
            if state.get(m) == 1:
                errs.append("dependency cycle: " + " -> ".join(path + [n, m]))
            elif state.get(m) is None:
                visit(m, path + [n])
        state[n] = 2

    for n in sorted(graph):
        if state.get(n) is None:
            visit(n, [])
    return errs


def order(doc):
    """Topological submission order of MPEG identifiers (dependencies first)."""
    ext = {e["identifier"]: [d for d in (e.get("dependencies") or []) if d.startswith("MPEG_")]
           for e in doc["extensions"] if e["entry_kind"] == "extension"}
    out, seen = [], set()

    def add(n, stack=()):
        if n in seen or n in stack or n not in ext:
            return
        for d in ext[n]:
            add(d, stack + (n,))
        seen.add(n)
        out.append(n)

    for n in sorted(ext):
        add(n)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", type=Path, default=ROOT / "registry/extensions.yaml")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    doc = lifecycle.load(a.registry)
    model = lifecycle.Model(lifecycle.load(ROOT / "registry/lifecycle.yaml"))
    errs = check(doc, model)
    if a.json:
        print(json.dumps({"problems": errs, "submission_order": order(doc)}, indent=1))
    else:
        for x in errs:
            print(f"ERROR {x}")
        print(f"dependencies: {len(doc['extensions'])} entries, {len(errs)} problems")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
