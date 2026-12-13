#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
# REUSE-IgnoreStart  (strings below quote SPDX and copyright lines of target files)
"""Derive the documented change record (changes.yaml) for one migrated package.

  python -I tools/build_package_changes.py --manifest pkg/source-manifest.json \
      --source-repo <clone> --out pkg/changes.yaml [--license-id LicenseRef-ISO-IEC-23090-14]

Only these change classes are generated; anything else is left for a human:
  M-any    remove dead `#reference-any` link target (type name kept as code)
  M-anchor add an explicit <a name> anchor before the heading that GitHub would
           resolve the existing link to (Khronos' link checker drops '_' and '.'
           from heading slugs and does not know GitHub's -1 de-duplication).
           Also: '-items' suffix (wetzel array convention) and case-only mismatch.
  M-path   repoint a broken schema link to the existing file in ./schema/
  L-spdx   SPDX header (copyright year from the existing "Copyright ISO/IEC <year>")
  L-license License section with the existing MPEG/ISO notice, only where missing
  L-ipstat IP Status / Trademarks sections, only where missing
  L-sample informative pointer to public ISO/IEC 23090-24 samples/reference software
Links that cannot be repaired by these rules are reported as UNRESOLVED.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mpeg_ext_validate import khronos_anchor, md_anchors, normalize_text  # noqa: E402

NOTICE = ('The use of the "MPEG scene description extensions" is subject to the license as accessible here: '
          'https://standards.iso.org/ and is subject to the IPR policy as accessible here: '
          'https://www.iso.org/iso-standards-and-patents.html.')
IPSTATUS = """
## IP Status

This extension is specified in ISO/IEC 23090-14. Its use is subject to the
ISO/IEC license and IPR policy referenced in the [License](#license) section.
Information on patent declarations for ISO/IEC standards is available
through the [ISO/IEC patent policy and database](https://www.iso.org/iso-standards-and-patents.html).
Publication of this extension in this repository does not grant any
additional rights.
"""
TRADEMARKS = """
## Trademarks

glTF is a trademark of The Khronos Group Inc. Other names may be trademarks
of their respective owners.
"""
SAMPLES = """
## Sample Content

Sample content (conformance assets) and the reference software for
ISO/IEC 23090-24 are published at <https://standards.iso.org/iso-iec/23090/-24/>.
"""


def github_slugs(lines):
    """[(line_index, line, slug, occurrence_of_identical_line)] with GitHub -N de-duplication."""
    seen, same, out, in_code = {}, {}, [], False
    for i, ln in enumerate(lines):
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        m = None if in_code else re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", ln)
        if not m:
            continue
        txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m.group(2))  # link text only
        txt = re.sub(r"<[^>]+>", "", txt).strip().lower()
        base = re.sub(r"[^\w\- ]", "", txt).replace(" ", "-")
        k = seen.get(base, 0)
        slug = base if k == 0 else f"{base}-{k}"
        seen[base] = k + 1
        same[ln] = same.get(ln, 0) + 1
        out.append((i, ln, slug, same[ln]))
    return out


def derive(text, schema_files, folder_files=frozenset()):
    transforms, unresolved = [], []
    if "[`any`](#reference-any)" in text:
        transforms.append(dict(id="M-any", category="M", type="replace", old="[`any`](#reference-any)", new="`any`",
                               description="remove dead #reference-any link target; type name kept as code"))
        text = text.replace("[`any`](#reference-any)", "`any`")
    lines = text.split("\n")
    kh, _ = md_anchors(text)
    slugs = github_slugs(lines)
    done = set()
    for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
        link = m.group(2)
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", link):
            continue
        path, _, anchor = link.partition("#")
        if path:
            if path.lstrip("./") in folder_files:
                continue
            name = Path(path).name
            cands = [n for n in (name, name.replace("MPEG_MPEG_", "MPEG_")) if n in schema_files]
            if not re.match(r"^\./schema/[^/]+$", path) or name not in schema_files:
                if cands and (path, cands[0]) not in done:
                    done.add((path, cands[0]))
                    transforms.append(dict(id=f"M-path-{len(transforms)}", category="M", type="replace",
                                           old=f"]({path})", new=f"](./schema/{cands[0]})",
                                           description=f"repoint schema link {path} to existing ./schema/{cands[0]}"))
                elif not cands:
                    unresolved.append(f"link target {path} not found")
            continue
        if not anchor or anchor in kh or anchor in done:
            continue
        explicit = set(re.findall(r'<a\s+(?:name|id)=["\']([^"\']+)["\']', text))
        alt = anchor.replace(".", "-")
        if alt != anchor and alt in explicit:
            done.add(anchor)
            transforms.append(dict(id=f"M-anchorref-{len(transforms)}", category="M", type="replace",
                                   old=f"(#{anchor})", new=f"(#{alt})",
                                   description=f"link #{anchor} -> existing explicit anchor #{alt}"))
            continue
        target = None
        for want in (anchor, anchor.lower(), re.sub(r"-items$", "", anchor.lower())):
            hit = [s for s in slugs if s[2] == want]
            if hit:
                target = hit[0]
                break
        if target:
            done.add(anchor)
            i, ln, slug, occ = target
            transforms.append(dict(id=f"M-anchor-{len(transforms)}", category="M", type="insert_before_line",
                                   line=ln, occurrence=occ, text=f'<a name="{anchor}"></a>',
                                   description=f"explicit anchor '{anchor}' for heading '{ln.strip()[:60]}' "
                                               f"(GitHub slug '{slug}'; Khronos checker slug '{khronos_anchor(ln.lstrip('#').strip())}')"))
            kh.add(anchor)
        else:
            unresolved.append(f"anchor #{anchor} has no matching heading")
    return transforms, unresolved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--source-repo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--license-id", default="LicenseRef-ISO-IEC-23090-14")
    a = ap.parse_args()
    rows = json.loads(a.manifest.read_text(encoding="utf-8"))
    doc = dict(source=sorted({f"{r['source_repo']}@{r['commit']}" for r in rows}), transforms=[], unresolved={}, notes=[])
    for r in rows:
        if not r["destination"].endswith("README.md"):
            continue
        folder = str(Path(r["destination"]).parent).replace("\\", "/")
        schema_files = {Path(x["destination"]).name for x in rows if x["destination"].startswith(folder + "/schema/")}
        text = normalize_text(subprocess.check_output(["git", "-C", str(a.source_repo), "show", f"{r['commit']}:{r['source_path']}"]))
        folder_files = {x["destination"][len(folder) + 1:] for x in rows if x["destination"].startswith(folder + "/")}
        ts, unres = derive(text, schema_files, folder_files)
        for t in ts:
            t["files"] = [r["destination"]]
            t["id"] = f"{Path(folder).name}:{t['id']}"
        doc["transforms"] += ts
        if unres:
            doc["unresolved"][r["destination"]] = unres
        yr = re.search(r"Copyright\s+(?:\(c\)\s*|©\s*)?ISO/IEC,?\s*(\d{4})", text)
        holder = f"{yr.group(1)} ISO/IEC" if yr else "ISO/IEC"
        if not yr:
            doc["notes"].append(f"{r['destination']}: no 'Copyright ISO/IEC <year>' line in source; header uses 'ISO/IEC' without year")
        doc["transforms"].append(dict(id=f"{Path(folder).name}:L-spdx", category="L", type="prepend", files=[r["destination"]],
                                      text=f"<!--\nSPDX-FileCopyrightText: {holder}\nSPDX-License-Identifier: {a.license_id}\n-->\n\n",
                                      description="in-file SPDX header (REUSE)"))
        heads = {h.strip().lower() for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", text, re.M)}
        tail = ""
        if "license" not in heads:
            tail += f"\n## License\n\nCopyright ISO/IEC{' ' + yr.group(1) if yr else ''}\n\n{NOTICE}\n"
            doc["notes"].append(f"{r['destination']}: License section missing in source; added with the notice used by all other MPEG extensions (needs coordinator confirmation)")
        tail += SAMPLES
        if not any("ip status" in h for h in heads):
            tail += IPSTATUS
        if not any("trademark" in h for h in heads):
            tail += TRADEMARKS
        doc["transforms"].append(dict(id=f"{Path(folder).name}:L-tail", category="L", type="append", files=[r["destination"]],
                                      text=tail, description="sections required by the glTF-Community checklist, added only where missing"))
    hdr = ("# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors\n# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools\n"
           "# Generated by tools/build_package_changes.py; reviewed before commit. Replayed by tools/apply_transforms.py and\n"
           "# checked by tools/mpeg_ext_validate.py. No schema (JSON) file is ever transformed.\n"
           "# REUSE-" "IgnoreStart\n")  # transform texts contain SPDX headers for the target files
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(hdr + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110) + "# REUSE-" "IgnoreEnd\n", encoding="utf-8", newline="\n")
    print(f"{len(doc['transforms'])} transforms; unresolved: {sum(len(v) for v in doc['unresolved'].values())}")
    for k, v in doc["unresolved"].items():
        for x in v:
            print("UNRESOLVED", k, x)


if __name__ == "__main__":
    main()
# REUSE-IgnoreEnd
