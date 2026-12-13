#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
# REUSE-IgnoreStart  (strings below are SPDX lines written into target files)
"""Write or check extension-local REUSE.toml files in a glTF-Community worktree.

  python -I tools/reuse_local.py --repo <glTF-Community worktree> --prefix MPEG --check
  python -I tools/reuse_local.py --repo <glTF-Community worktree> --prefix MPEG --write

Layout (Khronos review guidance on KhronosGroup/glTF-Community pull request 14, December 2026;
still under discussion there): every extension folder `extensions/<prefix>/<name>/` carries its own
`REUSE.toml` whose single annotation covers `**` relative to that folder. The repository-level
`REUSE.toml` is not changed by a vendor pull request. Adding or removing an extension is then only
adding or removing its folder.

The copyright and licence values of each folder are taken from the SPDX header of its README.md, so
the JSON schemas receive exactly the values the specification states. `precedence = "closest"`
keeps any in-file header authoritative.

--check fails when a folder has no REUSE.toml, when its content differs from the generated text, or
when the repository-level REUSE.toml names a path under extensions/<prefix>/. A passing check is
metadata only, never a licensing clearance (docs/licensing.md).
"""
import argparse
import re
import sys
from pathlib import Path

HEADER_RE = {
    "copyright": re.compile(r"^SPDX-FileCopyrightText:\s*(.+?)\s*$", re.M),
    "license": re.compile(r"^SPDX-License-Identifier:\s*(.+?)\s*$", re.M),
}


def readme_values(folder: Path):
    """(copyright, licence) from the SPDX header of folder/README.md, or (None, None)."""
    readme = folder / "README.md"
    if not readme.is_file():
        return None, None
    head = readme.read_text(encoding="utf-8").split("\n", 12)[:12]
    text = "\n".join(head)
    cr, lic = HEADER_RE["copyright"].search(text), HEADER_RE["license"].search(text)
    return (cr.group(1) if cr else None), (lic.group(1) if lic else None)


def toml_quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(name: str, copyright_text: str, license_id: str, standard: str = "") -> str:
    std = f" ({standard})" if standard else ""
    return (
        f"# SPDX-FileCopyrightText: {copyright_text}\n"
        f"# SPDX-License-Identifier: {license_id}\n"
        "\n"
        f"# REUSE annotations for the MPEG extension {name}{std}.\n"
        "# Paths are relative to this directory, so the extension directory is\n"
        "# self-contained. The Markdown specification carries its own SPDX header;\n"
        "# this entry covers every other file of the extension, in particular the\n"
        "# JSON schemas, which cannot carry a comment.\n"
        "version = 1\n"
        "\n"
        "[[annotations]]\n"
        'path = "**"\n'
        'precedence = "closest"\n'
        f"SPDX-FileCopyrightText = {toml_quote(copyright_text)}\n"
        f"SPDX-License-Identifier = {toml_quote(license_id)}\n"
    )


def folders(repo: Path, prefix: str):
    base = repo / "extensions" / prefix
    return sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def expected(folder: Path, standard: str, copyright_text=None, license_id=None):
    cr, lic = readme_values(folder)
    cr, lic = copyright_text or cr, license_id or lic
    if not cr or not lic:
        return None, f"{folder.name}: README.md has no SPDX header and no --copyright/--license given"
    return render(folder.name, cr, lic, standard), None


def root_mentions(repo: Path, prefix: str):
    root = repo / "REUSE.toml"
    if not root.is_file():
        return []
    # any annotation path that can reach the vendor folders: "extensions/MPEG", "extensions/MPEG/...",
    # "extensions/**", "extensions/*/...", "extensions/{...}" or a "**/..." pattern other than the plain "**" default
    pat = re.compile("[\"'](extensions/(" + re.escape(prefix) + "([/\"']|$)|[*{\\[]|[^/\"']*[*?])|\\*\\*/)")
    return [ln.strip() for ln in root.read_text(encoding="utf-8").splitlines()
            if pat.search(ln) and not ln.lstrip().startswith("#")]


def check(repo: Path, prefix: str, standard: str = "ISO/IEC 23090-14", copyright_text=None, license_id=None):
    """List of problems (empty = layout as specified)."""
    problems = []
    found = folders(repo, prefix)
    if not found:
        return [f"no folders under extensions/{prefix}/"]
    for f in found:
        text, err = expected(f, standard, copyright_text, license_id)
        if err:
            problems.append(err)
            continue
        local = f / "REUSE.toml"
        if not local.is_file():
            problems.append(f"{f.name}: REUSE.toml missing")
        elif local.read_bytes().replace(b"\r\n", b"\n") != text.encode("utf-8"):
            problems.append(f"{f.name}: REUSE.toml differs from the generated text")
    for ln in root_mentions(repo, prefix):
        problems.append(f"repository REUSE.toml names a vendor path: {ln}")
    return problems


def write(repo: Path, prefix: str, standard: str = "ISO/IEC 23090-14", copyright_text=None, license_id=None):
    written, problems = [], []
    for f in folders(repo, prefix):
        text, err = expected(f, standard, copyright_text, license_id)
        if err:
            problems.append(err)
            continue
        with open(f / "REUSE.toml", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written.append(f.name)
    return written, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--prefix", default="MPEG")
    ap.add_argument("--standard", default="ISO/IEC 23090-14", help="named in the comment of each file")
    ap.add_argument("--copyright", help="override the README value for every folder")
    ap.add_argument("--license", help="override the README value for every folder")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    if a.write:
        written, problems = write(a.repo, a.prefix, a.standard, a.copyright, a.license)
        print(f"wrote {len(written)} REUSE.toml file(s)")
        mentions = root_mentions(a.repo, a.prefix)
        if mentions:
            problems.append("repository REUSE.toml still names vendor paths; restore it to the upstream version")
    else:
        problems = check(a.repo, a.prefix, a.standard, a.copyright, a.license)
        print(f"extension-local REUSE layout: {len(folders(a.repo, a.prefix))} folder(s), {len(problems)} problem(s)")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
# REUSE-IgnoreEnd
