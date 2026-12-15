#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Publication eligibility gate for the public repository (docs/publication.md).

  python -I tools/publication_check.py [--restricted FILE] [--root DIR] [--commits RANGE]

Always (also in public CI, without the restricted record):
  - the register satisfies the public eligibility rules (tools/registry_report.py);
  - no tracked file is, or looks like, a restricted record or an internal view.
With --restricted FILE (WG 3 internal, before any push or publication):
  - the public value of every withheld field equals the value approved in the restricted record;
  - no tracked file name or text contains a restricted term, the identifier or name of a
    restricted entry, or a withheld value or one of its parts (split at ; , and parentheses). Text is compared
    after normalisation: case, whitespace and line breaks, JSON/HTML escapes, Markdown escapes
    and emphasis are ignored; UTF-16 files are decoded;
  - with --commits RANGE also the commit messages of RANGE and the current branch name.
Exit 0 = eligible for publication, 1 = findings, 2 = usage error.
Findings name the file and the rule, never the restricted text itself.
A term scan cannot recognise paraphrases; it supplements the human review of the approval gate.
"""
import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry_report as rr  # noqa: E402

# internal-view header line, and a restricted-record key with a value (YAML or JSON)
MARKER_RE = re.compile(r"RESTRICTED: generated with the restricted record|"
                       r"^[ \t{,]*[\"']?restricted_record_version[\"']?[ \t]*:[ \t]*\d", re.M)
MARKER_DEFINITIONS = {"tools/publication_check.py", "tools/registry_report.py"}
MIN_VALUE_LEN = 12  # shorter values (e.g. a bare table number) are too generic to scan for


def norm(s: str) -> str:
    s = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    s = html.unescape(s)
    s = re.sub(r"[\\*`]", "", s)
    return re.sub(r"\s+", " ", s).casefold().strip()


def decode(data: bytes):
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None  # binary


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout.decode("utf-8")


def tracked_files(root: Path):
    try:
        return [p for p in git(root, "ls-files", "-z").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        return [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]


def check_pinned(doc, restricted):
    """The public value of each withheld field must be the one approved in the restricted record."""
    errs = []
    public = {e["id"]: e for e in doc["extensions"]}
    for w in restricted.get("withheld_fields", []):
        pinned = w.get("public_values")
        if pinned is None:
            errs.append(f"entry {w['id']}: restricted record has no approved public_values")
            continue
        for f in w["fields"]:
            if f not in pinned:
                errs.append(f"entry {w['id']}: no approved public value for withheld field {f}")
            elif rr._get(public.get(w["id"]), f) != pinned[f]:
                errs.append(f"entry {w['id']}: public value of withheld field {f} differs from the approved value")
    return errs


def needles(restricted):
    """(label, normalised text) pairs that must not occur in the public tree. Labels never contain the text.
    Parts of a withheld value that occur in its approved public value are public and are skipped."""
    out = []
    public_terms = {norm(x["term"]) for x in restricted.get("public_terms", [])}  # public by another basis
    for i, t in enumerate(restricted.get("restricted_terms", [])):
        out.append((f"restricted term #{i + 1}", t))
    for r in restricted.get("entries", []):
        if r["entry_kind"] == "extension":
            out.append((f"identifier of restricted entry {r['id']}", r["identifier"]))
        out.append((f"name of restricted entry {r['id']}", r["name"]))
    for w in restricted.get("withheld_fields", []):
        for f, v in w["fields"].items():
            pv = (w.get("public_values") or {}).get(f)
            allowed = " | ".join(norm(x) for x in (pv if isinstance(pv, list) else [pv]) if isinstance(x, str))
            for j, s in enumerate(v if isinstance(v, list) else [v]):
                if not isinstance(s, str):
                    continue
                parts = [s] + [p for p in re.split(r"[;,()]", s) if p.strip() != s.strip()]
                for k, part in enumerate(parts):
                    n = norm(part)
                    if len(n) >= MIN_VALUE_LEN and n not in allowed and n not in public_terms:
                        out.append((f"withheld value {f}[{j}]{'' if k == 0 else f' part {k}'} of entry {w['id']}", part))
    return [(lab, norm(s)) for lab, s in out if s and norm(s)]


def scan_text(where, text, pairs, findings):
    t = norm(text)
    for lab, n in pairs:
        if n in t:
            findings.append((where, f"contains {lab}"))


def scan(root: Path, restricted=None, commits=None):
    findings = []
    doc = rr.load(root / "registry/extensions.yaml")
    for e in rr.validate(doc, restricted):
        findings.append(("registry/extensions.yaml", e))
    pairs = []
    if restricted is not None:
        findings += [("restricted record", e) for e in check_pinned(doc, restricted)]
        pairs = needles(restricted)
    for rel in tracked_files(root):
        if Path(rel).name.endswith((".restricted.yaml", ".restricted.json")) or "restricted" in rel.split("/")[:-1]:
            findings.append((rel, "restricted record file is tracked"))
        scan_text(f"path {rel}", rel.replace("/", " "), pairs, findings)
        try:
            text = decode((root / rel).read_bytes())
        except OSError:
            continue
        if text is None:
            continue
        if rel not in MARKER_DEFINITIONS and MARKER_RE.search(text):
            findings.append((rel, "contains a restricted-record or internal-view marker"))
        scan_text(rel, text, pairs, findings)
    if commits:
        for block in git(root, "log", "--format=%H%x00%B%x01", commits).split("\x01"):
            if block.strip():
                h, _, msg = block.strip().partition("\0")
                scan_text(f"commit {h[:12]} message", msg, pairs, findings)
                if MARKER_RE.search(msg):
                    findings.append((f"commit {h[:12]} message", "contains a restricted-record marker"))
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
        scan_text("current branch name", branch.replace("/", " "), pairs, findings)
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--restricted", type=Path, help="restricted record (WG 3 internal); enables the content scan")
    ap.add_argument("--commits", help="git revision range whose commit messages are scanned, e.g. BASE..HEAD")
    a = ap.parse_args()
    root = a.root.resolve()
    restricted = None
    if a.restricted:
        rp = a.restricted.resolve()
        if root in rp.parents:
            print("ERROR the restricted record must be kept outside the repository")
            return 2
        restricted = rr.load(rp)
    f = scan(root, restricted, a.commits)
    for where, msg in f:
        print(f"FINDING {where}: {msg}")
    scope = "with restricted record" if restricted is not None else "public rules only (no restricted record given)"
    print(f"publication check ({scope}): {len(f)} finding(s)")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
