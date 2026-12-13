#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Regenerate migrated Markdown files from their pinned source + documented transforms.

  python -I tools/apply_transforms.py --manifest manifest.json --changes changes.yaml \
      --source-repo <clone> --dest-repo <glTF-Community worktree> [--only T1 T2 ...]

Writes each Markdown destination as normalize(apply(changes, normalize(source))).
JSON files are copied byte-identical (only EOL/trailing whitespace normalized).
Using the same transform engine as the validator guarantees that the change
record and the produced files cannot drift apart.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mpeg_ext_validate import apply_transforms, load_yaml, normalize_text  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--changes", type=Path, required=True)
    ap.add_argument("--source-repo", type=Path, required=True)
    ap.add_argument("--dest-repo", type=Path, required=True)
    ap.add_argument("--only", nargs="*", help="apply only these transform ids (in file order)")
    ap.add_argument("--category", help="apply only transforms of this category (e.g. M or L)")
    a = ap.parse_args()
    changes = load_yaml(a.changes)
    if a.only:
        changes["transforms"] = [t for t in changes["transforms"] if t["id"] in a.only]
    if a.category:
        changes["transforms"] = [t for t in changes["transforms"] if t.get("category") == a.category]
    applied = {}
    for row in json.loads(a.manifest.read_text(encoding="utf-8")):
        src = subprocess.check_output(["git", "-C", str(a.source_repo), "show", f"{row['commit']}:{row['source_path']}"])
        out = a.dest_repo / row["destination"]
        if not row["destination"].endswith((".md", ".json")):
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(src)  # figures and other binaries: byte-identical
            continue
        text = normalize_text(src)
        if row["destination"].endswith(".md"):
            text = normalize_text(apply_transforms(text, row["destination"], changes, applied).encode("utf-8"))
        out = a.dest_repo / row["destination"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(text.encode("utf-8"))
    for t in changes["transforms"]:
        n = sum(c for _, c in applied.get(t["id"], []))
        flag = "" if t.get("expected_total") in (None, n) else f"  (expected {t['expected_total']})"
        print(f"{t['id']}: {n}{flag}")


if __name__ == "__main__":
    main()
