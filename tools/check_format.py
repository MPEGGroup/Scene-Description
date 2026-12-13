#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Text format check: LF line endings, no trailing whitespace, final newline.

  python -I tools/check_format.py [--base COMMIT] [--root DIR]

Files added by the proposal are checked completely. In files that existed at --base
(default: the merge base with origin/main), only added lines are checked, so that pre-existing
upstream content is never rewritten by this proposal. Pre-existing files under the extension
folders (MPEG_*/, "Related work/") are out of scope; new files there are checked.
Exit 0 = clean, 1 = findings, 2 = no usable base (the base must be a commit other than HEAD).
"""
import argparse
import subprocess
import sys
from pathlib import Path

OUT_OF_SCOPE = ("MPEG_", "Related work/")
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".glb", ".bin", ".zip"}


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout.decode("utf-8")


def line_problems(line: str):
    out = []
    if line.endswith("\r"):
        out.append("CRLF line ending")
        line = line[:-1]
    if line != line.rstrip(" \t"):
        out.append("trailing whitespace")
    return out


def check(root: Path, base=None):
    findings = []
    files = [p for p in git(root, "ls-files", "-z").split("\0") if p]
    existing = set(git(root, "ls-tree", "-r", "-z", "--name-only", base).split("\0")) if base else set()
    for rel in files:
        if (rel.startswith(OUT_OF_SCOPE) and rel in existing) or Path(rel).suffix.lower() in BINARY_SUFFIXES:
            continue
        data = (root / rel).read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if rel in existing:
            diff = git(root, "diff", "--no-color", "-U0", base, "--", rel)
            added = [ln[1:] for ln in diff.split("\n") if ln.startswith("+") and not ln.startswith("+++")]
            for ln in added:
                for msg in line_problems(ln):
                    findings.append((rel, f"added line: {msg}"))
            continue
        for no, ln in enumerate(text.split("\n"), 1):
            for msg in line_problems(ln):
                findings.append((rel, f"line {no}: {msg}"))
        if text and not text.endswith("\n"):
            findings.append((rel, "no final newline"))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--base", help="commit of the public baseline (pre-existing files: added lines only)")
    a = ap.parse_args()
    base = a.base
    try:
        if not base:
            base = git(a.root, "merge-base", "HEAD", "origin/main").strip()
        base = git(a.root, "rev-parse", "--verify", base + "^{commit}").strip()
        head = git(a.root, "rev-parse", "HEAD").strip()
    except (OSError, subprocess.CalledProcessError):
        print("ERROR no usable base commit; pass --base <public baseline> (in CI: fetch-depth 0)")
        return 2
    if base == head:
        print("ERROR base equals HEAD: nothing would be checked; pass the baseline of the change")
        return 2
    f = check(a.root, base)
    for rel, msg in f:
        print(f"FORMAT {rel}: {msg}")
    print(f"format check (base {base[:12]}): {len(f)} finding(s)")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
