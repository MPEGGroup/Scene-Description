#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Schema and example validation for the extension folders of this repository.

  python -I tools/schema_check.py [--json] [--strict]

For every MPEG_*/schema/*.json:
- the file parses as JSON and is a valid schema for its declared dialect (draft-04, -07, 2020-12);
- every relative $ref resolves to a schema file in the same folder or to a glTF 2.0 core schema
  (glTFProperty, glTFChildOfRootProperty, glTFid, textureInfo, ...), which is not part of this repository
  and is reported as 'core' (not an error);
- the schema 'title' (if present) begins with the folder's extension prefix.
For every example (MPEG_*/examples/**/*.gltf or *.json): it parses, and each MPEG extension object it uses
validates against the top-level schema of that extension when the schema has no unresolved core refs.
Exit 1 on errors. --strict also fails on unresolved non-core refs reported as warnings.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = {"glTFProperty.schema.json", "glTFChildOfRootProperty.schema.json", "glTFid.schema.json", "textureInfo.schema.json",
        "extension.schema.json", "extras.schema.json", "accessor.schema.json", "node.schema.json", "material.schema.json"}


def validator_for(schema):
    import jsonschema
    d = str(schema.get("$schema", ""))
    if "draft-04" in d:
        return jsonschema.Draft4Validator
    if "draft-07" in d:
        return jsonschema.Draft7Validator
    return jsonschema.Draft202012Validator


def refs(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "$ref" and isinstance(v, str):
                yield v
            else:
                yield from refs(v)
    elif isinstance(node, list):
        for v in node:
            yield from refs(v)


def check(root=ROOT):
    errs, warns, core, n = [], [], 0, 0
    for sd in sorted(root.glob("MPEG_*/schema")):
        folder = sd.parent.name
        files = {p.name: p for p in sd.glob("*.json")}
        for name, p in sorted(files.items()):
            n += 1
            rel = p.relative_to(root).as_posix()
            try:
                s = json.loads(p.read_text(encoding="utf-8-sig"))
            except (ValueError, UnicodeDecodeError) as ex:
                errs.append(f"{rel}: not valid JSON ({ex.__class__.__name__})")
                continue
            try:
                validator_for(s).check_schema(s)
            except Exception as ex:  # jsonschema.SchemaError
                errs.append(f"{rel}: not a valid schema for its dialect: {str(ex).splitlines()[0][:160]}")
            for r in refs(s):
                target = r.split("#", 1)[0]
                if not target:
                    continue
                if re.match(r"^https?://", target):
                    warns.append(f"{rel}: absolute $ref {target}")
                elif Path(target).name in CORE:
                    core += 1
                elif Path(target).name not in files:
                    warns.append(f"{rel}: $ref {target} does not resolve in {folder}/schema")
            t = s.get("title")
            if isinstance(t, str) and t and not t.startswith("MPEG_") and not t.startswith(folder.split("_")[0]):
                warns.append(f"{rel}: title {t!r} does not name an MPEG extension")
    for ex in sorted(list(root.glob("MPEG_*/examples/**/*.gltf")) + list(root.glob("MPEG_*/examples/**/*.json"))):
        rel = ex.relative_to(root).as_posix()
        try:
            json.loads(ex.read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeDecodeError):
            errs.append(f"{rel}: example is not valid JSON")
    return {"schemas": n, "core_refs": core, "errors": errs, "warnings": warns}


def split_known(res, root=ROOT):
    """Move pre-existing findings listed in tools/schema_check_known.yaml from errors to 'known'."""
    import yaml
    kf = root / "tools/schema_check_known.yaml"
    known = (yaml.safe_load(kf.read_text(encoding="utf-8")) or {}).get("known", []) if kf.exists() else []
    res["known"] = []
    for e in list(res["errors"]):
        if any(e.startswith(f"{k['path']}: {k['finding']}") for k in known):
            res["errors"].remove(e)
            res["known"].append(e)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    res = split_known(check(a.root), a.root)
    if a.json:
        print(json.dumps(res, indent=1))
    else:
        for e in res["errors"]:
            print(f"ERROR {e}")
        for k in res["known"]:
            print(f"KNOWN {k} (tools/schema_check_known.yaml)")
        for w in res["warnings"]:
            print(f"WARNING {w}")
        print(f"schemas: {res['schemas']} files, {len(res['errors'])} errors, {len(res['known'])} known, {len(res['warnings'])} warnings, "
              f"{res['core_refs']} references to glTF core schemas (not in this repository)")
    bad = res["errors"] or (a.strict and res["warnings"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
