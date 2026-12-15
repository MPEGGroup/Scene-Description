#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Build a source-to-destination provenance manifest for a migrated package.

  python -I tools/make_source_manifest.py --source-repo <clone> --commit <sha> \
      --source-prefix extensions/2.0/Vendor/ --dest-prefix extensions/MPEG/ \
      --dest-repo <glTF-Community worktree> --folders MPEG_media MPEG_... \
      [--source-label KhronosGroup/glTF] --out manifest.json [--csv manifest.csv]

For every source file the manifest records source repo/commit/path, git blob id,
SHA-256 and size, and the destination path with its current SHA-256 and blob id,
so that reviewers can verify provenance without trusting this tool.
"""
import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path


def git(repo, *a):
    return subprocess.check_output(["git", "-C", str(repo), *a])


def blob_id(b: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-repo", type=Path, required=True)
    ap.add_argument("--source-label", default="")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--source-prefix", required=True)
    ap.add_argument("--dest-prefix", required=True)
    ap.add_argument("--dest-repo", type=Path, required=True)
    ap.add_argument("--folders", nargs="+", required=True)
    ap.add_argument("--rename", nargs="*", default=[], help="src_folder=dst_folder")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    a = ap.parse_args()
    ren = dict(r.split("=", 1) for r in a.rename)
    rows = []
    for folder in a.folders:
        prefix = a.source_prefix + folder + "/"
        paths = git(a.source_repo, "ls-tree", "-r", "--name-only", a.commit, "--", prefix).decode().split("\n")
        for p in filter(None, paths):
            data = git(a.source_repo, "show", f"{a.commit}:{p}")
            dst = a.dest_prefix + ren.get(folder, folder) + "/" + p[len(prefix):]
            dpath = a.dest_repo / dst
            db = dpath.read_bytes() if dpath.exists() else None
            rows.append(dict(
                source_repo=a.source_label, commit=a.commit,
                source_path=p, source_git_blob=blob_id(data), source_sha256=hashlib.sha256(data).hexdigest(),
                source_bytes=len(data), destination=dst,
                destination_sha256=hashlib.sha256(db).hexdigest() if db is not None else None,
                destination_git_blob=blob_id(db) if db is not None else None,
                byte_identical=(db == data) if db is not None else None,
                kind=Path(p).suffix.lstrip(".").lower()))
    a.out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8", newline="\n")
    if a.csv:
        with a.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"{len(rows)} files; byte-identical: {sum(1 for r in rows if r['byte_identical'])}")


if __name__ == "__main__":
    main()
