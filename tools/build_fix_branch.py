#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
# REUSE-IgnoreStart  (strings below quote SPDX and copyright lines of target files)
"""Build an isolated fix branch for a staged glTF-Community package (class A/B corrections).

  python -I tools/build_fix_branch.py --repo <glTF-Community worktree> --base mpeg/pkg-2576-lighting \
      --branch mpeg/fix-2576-lighting --source-repo <KhronosGroup/glTF clone> \
      --pkg-dir migration/packages/pr-2576 --fix migration/packages/fix-2576/fix.yaml \
      --out-dir migration/packages/fix-2576

fix.yaml:
  message: commit message
  moves: {extensions/MPEG/MPEG_lighting/README.md: [extensions/MPEG/MPEG_lights_punctual/README.md, ...],
          extensions/MPEG/MPEG_lighting/schema/X.schema.json: [extensions/MPEG/MPEG_lights_punctual/schema/X.schema.json]}
  transforms: [ ... same format as changes.yaml; set schema: true for JSON corrections ... ]
  repo_edits: [{file: REUSE.toml, old: "...", new: "..."}]   # literal, must occur exactly once

Every destination file is recomputed from its pinned source: Markdown = normalized source + all documented
transforms (package transforms remapped to the new paths, then the fix transforms); JSON = base file unless a
schema transform applies (then normalized source + schema transforms); other files = base bytes (moved
byte-identical). Files without fix transforms must reproduce the base branch content exactly (guard).
Writes <out-dir>/changes.yaml (combined) and <out-dir>/source-manifest.json (new destinations and hashes).
The base branch is never modified.
"""
import argparse
import copy
import fnmatch
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mpeg_ext_validate import apply_transforms, json_equal, normalize_text  # noqa: E402  same replay as the validator


def git(repo, *a, binary=False, check=True):
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True)
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.decode('utf-8', 'replace')}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--source-repo", type=Path, required=True)
    ap.add_argument("--pkg-dir", type=Path, required=True)
    ap.add_argument("--fix", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    fix = yaml.safe_load(a.fix.read_text(encoding="utf-8"))
    manifest = json.loads((a.pkg_dir / "source-manifest.json").read_text(encoding="utf-8"))
    pkg_changes = yaml.safe_load((a.pkg_dir / "changes.yaml").read_text(encoding="utf-8"))
    moves = fix.get("moves", {})

    def dests(d):
        return moves.get(d, [d])

    combined = copy.deepcopy(pkg_changes)
    fanned = set()  # package transforms whose files were copied to several destinations
    for t in combined.get("transforms", []):
        new_files = sorted({n for f in t.get("files", []) for n in dests(f)})
        if len(new_files) > len(t.get("files", [])):
            fanned.add(t["id"])
        t["files"] = new_files
    combined["transforms"] = combined.get("transforms", []) + fix.get("transforms", [])
    fix_ids = {t["id"] for t in fix.get("transforms", [])}
    combined.setdefault("fixes", {})["base"] = f"{a.base}@{git(a.repo, 'rev-parse', a.base).strip()}"

    if git(a.repo, "rev-parse", "--verify", "-q", a.branch, check=False).strip():
        raise SystemExit(f"branch {a.branch} exists; refusing to overwrite")
    if git(a.repo, "status", "--porcelain", "--untracked-files=all").strip():
        raise SystemExit("worktree has local changes or untracked files; refusing to build (nothing would be discarded)")
    unknown = sorted(set(moves) - {r["destination"] for r in manifest})
    if unknown:
        raise SystemExit("moves name files that are not package destinations: " + ", ".join(unknown))
    git(a.repo, "switch", "-q", "-c", a.branch, a.base)
    try:
        build(a, fix, manifest, combined, fix_ids, fanned, dests, moves)
    except BaseException:
        git(a.repo, "switch", "-q", "-f", a.base, check=False)
        git(a.repo, "branch", "-D", a.branch, check=False)
        raise


def build(a, fix, manifest, combined, fix_ids, fanned, dests, moves):
    new_rows, problems, applied_all = [], [], {}
    fix_applied = {}
    touched_paths = set()
    for row in manifest:
        src = git(a.source_repo, "show", f"{row['commit']}:{row['source_path']}", binary=True)
        base_bytes = git(a.repo, "show", f"{a.base}:{row['destination']}", binary=True)
        for d in dests(row["destination"]):
            touched = any(fnmatch.fnmatch(d, g) for t in fix.get("transforms", []) if t["id"] in fix_ids for g in t.get("files", []))
            if d.endswith(".md"):
                out = apply_transforms(normalize_text(src), d, combined, applied_all).encode("utf-8")
            elif d.endswith(".json") and touched:
                sch = {"transforms": [t for t in combined["transforms"] if t.get("schema")]}  # all documented schema corrections (stacked branches)
                out = apply_transforms(normalize_text(src), d, sch, applied_all).encode("utf-8")
            else:
                out = base_bytes
            # Guard: what is carried over unchanged must itself be the documented source state.
            if not touched:
                if d.endswith(".md") and d == row["destination"] and normalize_text(out) != normalize_text(base_bytes):
                    problems.append(f"guard: {d} not reproduced from source + package transforms")
                elif d.endswith(".json"):
                    sch = {"transforms": [t for t in combined["transforms"] if t.get("schema")]}
                    try:
                        exp = json.loads(apply_transforms(normalize_text(src), d, sch, {}))
                        if not json_equal(exp, json.loads(out)):
                            problems.append(f"guard: {d} (JSON) differs from source + documented schema corrections")
                    except ValueError:
                        if normalize_text(src) != normalize_text(out):
                            problems.append(f"guard: {d} is not valid JSON and differs from source")
                elif not d.endswith(".md") and out != src:
                    problems.append(f"guard: {d} (binary) differs from source bytes")
            touched_paths.add(d)
            p = a.repo / d
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(out)
            r = dict(row, destination=d, destination_sha256=hashlib.sha256(out).hexdigest(),
                     destination_git_blob=hashlib.sha1(b"blob %d\0" % len(out) + out).hexdigest(),
                     byte_identical=out == src)
            new_rows.append(r)
        if row["destination"] not in dests(row["destination"]):
            git(a.repo, "rm", "-q", "--cached", row["destination"])
            (a.repo / row["destination"]).unlink(missing_ok=True)
            touched_paths.add(row["destination"])
    for e in fix.get("repo_edits", []):
        f = a.repo / e["file"]
        text = f.read_text(encoding="utf-8")
        if text.count(e["old"]) != 1:
            problems.append(f"repo edit in {e['file']}: expected exactly one occurrence of {e['old'][:60]!r}")
            continue
        f.write_text(text.replace(e["old"], e["new"]), encoding="utf-8", newline="\n")
    for p in sorted({str(Path(m).parent) for m in moves}, reverse=True):  # remove emptied folders
        q = a.repo / p
        while q.exists() and q.is_dir() and not any(q.iterdir()):
            q.rmdir()
            q = q.parent
    for t in combined.get("transforms", []):
        if t["id"] in fix_ids:
            n = sum(k for _, k in applied_all.get(t["id"], []))
            if n == 0:
                problems.append(f"fix transform {t['id']} never applied")
            elif t.get("expected_total") is None:
                problems.append(f"fix transform {t['id']} has no expected_total (applied {n})")
            elif n != t["expected_total"]:
                problems.append(f"fix transform {t['id']} applied {n} time(s); expected {t['expected_total']}")
    for t in combined.get("transforms", []):  # a package transform replayed in N copies of a split file
        if t["id"] in fanned and "expected_total" in t:
            n = sum(k for _, k in applied_all.get(t["id"], []))
            if n != t["expected_total"]:
                t["description"] = (t.get("description", "") + f" [expected_total {t['expected_total']} -> {n}: "
                                    "file copied to several destinations by the fix]").strip()
                t["expected_total"] = n
    if problems:
        print("\n".join(problems))
        raise SystemExit("aborted; fix branch removed")
    paths = sorted(touched_paths | {e["file"] for e in fix.get("repo_edits", [])})
    git(a.repo, "add", "-A", "--", *paths)  # only the computed paths, never stray files
    git(a.repo, "commit", "-q", "-m", fix["message"])
    a.out_dir.mkdir(parents=True, exist_ok=True)
    hdr = ("# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors\n# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools\n"
           f"# Combined transforms for {a.branch}: package transforms (paths remapped) + fix transforms {sorted(fix_ids)}.\n"
           "# Generated by tools/build_fix_branch.py from fix.yaml; replayed by tools/mpeg_ext_validate.py.\n"
           "# REUSE-" "IgnoreStart\n")  # transform texts contain SPDX headers for the target files
    (a.out_dir / "changes.yaml").write_text(hdr + yaml.safe_dump(combined, sort_keys=False, allow_unicode=True, width=110) + "# REUSE-" "IgnoreEnd\n",
                                            encoding="utf-8", newline="\n")
    (a.out_dir / "source-manifest.json").write_text(json.dumps(new_rows, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{a.branch} @ {git(a.repo, 'rev-parse', '--short', 'HEAD').strip()}: {len(new_rows)} files; transforms {sorted(fix_ids)}")


if __name__ == "__main__":
    main()
# REUSE-IgnoreEnd
