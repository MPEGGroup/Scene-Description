#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""REUSE check scoped to the files of this proposal (docs/licensing.md section 5.2).

  python -I tools/check_reuse.py --base COMMIT [--root DIR]

Fails on bad, deprecated, missing or unused licences, read errors and invalid SPDX expressions,
and on missing copyright or licence information in any file that did not exist at --base.
Files that existed at --base and still lack information are listed: their licensing is an open
WG 3 decision and they are not relabelled. Files with REUSE ignore regions are listed with the
number of lines that REUSE does not read; those lines need the human review of the approval gate.

This is a metadata check. A pass means that the files carry machine-readable copyright and licence
information and that the referenced licence texts exist. It is not a licensing or legal clearance
(docs/licensing.md section 5.3). Exit 0 = clean, 1 = findings, 2 = usage error.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# split literals: a literal marker would open an ignore region in this file
MARKER = re.compile("REUSE-" "Ignore(Start|End)")


def decode(data):
    """Decode like REUSE does in practice: UTF-16 or UTF-8 with BOM, else UTF-8, else latin-1 (never fails)."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    if data[:3] == b"\xef\xbb\xbf":
        return data[3:].decode("utf-8", errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def ignored_lines(root, rel):
    """Number of lines inside REUSE ignore regions of a tracked file (0 if none or unreadable).

    A line that holds a marker is not counted. Markers are taken in order within a line, so a
    region that opens and closes on the same line leaves the following lines outside the region.
    """
    try:
        text = decode((root / rel).read_bytes())
    except OSError:
        return 0
    n, inside = 0, False
    for line in text.splitlines():
        marks = MARKER.findall(line)
        if marks:
            inside = marks[-1] == "Start"
        elif inside:
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--base", required=True, help="commit of the public baseline")
    a = ap.parse_args()
    root = a.root.resolve()
    try:
        pre = set(subprocess.run(["git", "-C", str(root), "ls-tree", "-r", "-z", "--name-only", a.base],
                                 check=True, capture_output=True).stdout.decode("utf-8").split("\0"))
    except (OSError, subprocess.CalledProcessError):
        print("ERROR base commit not available")
        return 2
    r = subprocess.run([sys.executable, "-m", "reuse", "--root", str(root), "lint", "--json"], capture_output=True)
    try:
        d = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        print("ERROR reuse lint --json failed: " + r.stderr.decode("utf-8", "replace")[-300:])
        return 2
    nc = d["non_compliant"]
    findings = []
    for k in ("bad_licenses", "deprecated_licenses", "licenses_without_extension", "missing_licenses",
              "unused_licenses", "read_errors"):
        findings += [f"{k}: {x}" for x in nc.get(k) or []]
    for f in d["files"]:
        findings += [f"invalid SPDX expression in {f['path']}" for e in f["spdx_expressions"] if not e["is_valid"]]
    open_items = set()
    for k in ("missing_copyright_info", "missing_licensing_info"):
        for x in nc.get(k) or []:
            rel = Path(x).resolve().relative_to(root).as_posix() if Path(x).is_absolute() else Path(x).as_posix()
            (open_items.add(rel) if rel in pre else findings.append(f"{k}: {rel}"))
    ls = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True)
    if ls.returncode:
        print("ERROR git ls-files failed")
        return 2
    ignored = {}
    for rel in sorted(x for x in ls.stdout.decode("utf-8").split("\0") if x):
        n = ignored_lines(root, rel)
        if n:
            ignored[rel] = n
    for x in findings:
        print("REUSE", x)
    for rel, n in ignored.items():
        print(f"IGNORED {n} line(s) not read by REUSE: {rel}")
    print(f"reuse check: {len(findings)} finding(s); {len(open_items)} pre-existing file(s) without licence "
          f"information (open WG 3 decision); {len(ignored)} file(s) with REUSE ignore regions (human review). "
          "Metadata check only, not a licensing clearance.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
