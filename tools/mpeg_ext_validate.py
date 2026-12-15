#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Validate MPEG glTF extension packages laid out for KhronosGroup/glTF-Community.

Usage (from anywhere):
  python -I tools/mpeg_ext_validate.py --repo <glTF-Community checkout> \
      [--prefix MPEG] [--only NAME ...] \
      [--gltf-repo <KhronosGroup/glTF clone> --gltf-commit <sha>] \
      [--source-manifest manifest.json] [--changes changes.yaml] \
      [--registry registry/extensions.yaml] [--expected-license LicenseRef-...] \
      [--expected-copyright ISO/IEC] [--online] [--run-precommit] [--run-reuse] \
      --out <report-basename>

Every check yields one of PASS, FAIL, BLOCKED, NOT RUN or SKIP. SKIP and
NOT RUN always carry a reason; nothing is skipped silently. The tool never
modifies the checked repository (pre-commit is run on a temporary copy).

Validation levels are kept apart on purpose:
  syntax      JSON parses, files are UTF-8/LF
  schema      schemas are valid draft-07 / 2020-12 documents and all $ref resolve
  equivalence migrated files equal their pinned source except documented edits
  runtime     conformance of an implementation; NOT established by this tool
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

STATUSES = ("PASS", "FAIL", "BLOCKED", "NOT RUN", "SKIP")
SAMPLE_SUFFIXES = {".gltf", ".glb", ".bin", ".mp4", ".m4s", ".mpd", ".ktx2", ".wav", ".ply", ".spz", ".hjif"}
FIGURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp"}
NAME_RE = r"^{p}_[a-z0-9]+(?:_[a-z0-9]+)*$"
MPEG_NAME_IN_TEXT = re.compile(r"\bMPEG_[A-Za-z0-9_]+")


class Report:
    def __init__(self):
        self.results: list[dict] = []

    def add(self, check, level, target, status, message="", evidence=None):
        assert status in STATUSES, status
        if status in ("SKIP", "NOT RUN", "BLOCKED") and not message:
            raise ValueError(f"{check}: {status} needs a reason")
        self.results.append(dict(check=check, level=level, target=target, status=status,
                                 message=message, evidence=evidence))

    def counts(self):
        c = {s: 0 for s in STATUSES}
        for r in self.results:
            c[r["status"]] += 1
        return c


# ---------------------------------------------------------------- helpers
def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(repo, *args) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def khronos_anchor(text: str) -> str:
    """Anchor algorithm of glTF-Community .github/workflows/check_markdown_links.py."""
    a = text.lower()
    a = re.sub(r"[^a-z0-9\s-]", "", a)
    return re.sub(r"\s+", "-", a.strip())


def github_anchor(text: str) -> str:
    """Approximation of GitHub's heading slug (keeps '_' and '-')."""
    a = re.sub(r"<[^>]+>", "", text).strip().lower()
    a = re.sub(r"[^\w\- ]", "", a)
    return a.replace(" ", "-")


def md_anchors(content: str):
    kh, gh = set(), set()
    in_code = False
    for line in content.split("\n"):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line.strip())
        if m:
            kh.add(khronos_anchor(m.group(2)))
            gh.add(github_anchor(m.group(2)))
    for m in re.finditer(r'<a\s+(?:name|id)=["\']([^"\']+)["\']', content):
        kh.add(m.group(1))
        gh.add(m.group(1))
    return kh, gh


def md_links(content: str):
    in_code = False
    for n, line in enumerate(content.split("\n"), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line):
            yield n, m.group(2)


def exists_case_sensitive(path: Path) -> bool:
    """Path.exists() is case-insensitive on Windows/macOS; Linux CI is not."""
    # Not Path.resolve(): on Windows it returns the on-disk case and would hide a case mismatch.
    path = Path(os.path.normpath(os.path.abspath(path)))
    if not path.exists():
        return False
    parts = path.parts
    cur = Path(parts[0])
    for part in parts[1:]:
        try:
            names = {p.name for p in cur.iterdir()}
        except OSError:
            return False
        if part not in names:
            return False
        cur = cur / part
    return True


def strip_spdx_header(text: str) -> str:
    # REUSE-IgnoreStart
    return re.sub(r"\A<!--\s*\nSPDX-FileCopyrightText:[^\n]*\nSPDX-License-Identifier:[^\n]*\n-->\n\n?", "", text)
    # REUSE-IgnoreEnd


def normalize_text(b: bytes) -> str:
    t = b.decode("utf-8-sig")
    lines = [ln.rstrip(" \t\r") for ln in t.replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).rstrip("\n") + "\n"


# ---------------------------------------------------------------- core schemas
def load_core_schemas(args, report):
    core = {}
    if args.gltf_repo and args.gltf_commit:
        try:
            names = git(args.gltf_repo, "ls-tree", "--name-only", args.gltf_commit,
                        "specification/2.0/schema/").decode().split()
            for n in names:
                core[Path(n).name] = json.loads(git(args.gltf_repo, "show", f"{args.gltf_commit}:{n}"))
            report.add("core-schema-catalog", "schema", f"KhronosGroup/glTF@{args.gltf_commit[:12]}",
                       "PASS", f"{len(core)} core schemas loaded")
        except Exception as e:  # noqa: BLE001
            report.add("core-schema-catalog", "schema", "KhronosGroup/glTF", "BLOCKED", f"cannot load core schemas: {e}")
    else:
        report.add("core-schema-catalog", "schema", "KhronosGroup/glTF", "BLOCKED",
                   "no --gltf-repo/--gltf-commit given; core $ref targets cannot be resolved")
    return core


# ---------------------------------------------------------------- checks
def check_files(ext_dir: Path, name: str, report):
    files = sorted(p for p in ext_dir.rglob("*") if p.is_file())
    bad = [str(p.relative_to(ext_dir)) for p in files if p.suffix.lower() in SAMPLE_SUFFIXES]
    report.add("no-sample-assets", "repository", name, "FAIL" if bad else "PASS",
               ("sample/media assets must be hosted externally: " + ", ".join(bad)) if bad else "no sample assets")
    other = [str(p.relative_to(ext_dir)) for p in files
             if p.suffix.lower() not in {".md", ".json"} | FIGURE_SUFFIXES | SAMPLE_SUFFIXES
             and p != ext_dir / "REUSE.toml"]  # extension-local REUSE annotations (tools/reuse_local.py)
    if other:
        report.add("unclassified-files", "repository", name, "FAIL", "unclassified files: " + ", ".join(other))
    return files


def check_naming(ext_dir: Path, name: str, prefix: str, exceptions: dict, report):
    ok = re.match(NAME_RE.format(p=prefix), name) is not None
    if ok:
        report.add("extension-naming", "repository", name, "PASS", "PREFIX_lowercase_snake_case")
    elif isinstance(exceptions.get(name), dict) and exceptions[name].get("accepted"):
        # Khronos guidance (December 2026): existing MPEG identifiers may keep capitalisation after the prefix
        report.add("extension-naming", "repository", name, "PASS",
                   f"retained identifier with capitalisation after the prefix; exception accepted: "
                   f"{exceptions[name].get('basis', 'basis not given')}")
    elif name in exceptions:
        report.add("extension-naming", "repository", name, "FAIL",
                   f"violates glTF-Community naming (uppercase after prefix); documented exception "
                   f"candidate: {exceptions[name]}. Needs Khronos-accepted exception or MPEG decision; "
                   f"identifier must not be renamed silently")
    else:
        report.add("extension-naming", "repository", name, "FAIL",
                   "violates glTF-Community naming rule extensions/PREFIX/PREFIX_lowercase_name")
    readme = ext_dir / "README.md"
    if not readme.exists():
        report.add("spec-present", "repository", name, "FAIL", "README.md missing")
        return
    report.add("spec-present", "repository", name, "PASS", "README.md present")
    text = strip_spdx_header(readme.read_text(encoding="utf-8"))
    m = re.search(r"^#\s+(.+?)\s*$", text, re.M)
    title = m.group(1).strip() if m else ""
    report.add("directory-matches-title", "repository", name, "PASS" if title == name else "FAIL",
               f"README title '{title}' vs folder '{name}'")
    for sch in sorted((ext_dir / "schema").glob("*.json")) if (ext_dir / "schema").exists() else []:
        stem = sch.name
        mentioned = MPEG_NAME_IN_TEXT.findall(stem)
        if not any(x.split(".")[0].startswith(name) or name in stem for x in mentioned):
            report.add("schema-file-naming", "repository", f"{name}/schema/{stem}", "FAIL",
                       f"schema file name does not contain the extension name {name}")


def check_json_and_schema(ext_dir: Path, name: str, core: dict, report):
    try:
        import jsonschema
        from referencing import Registry, Resource
        from referencing.jsonschema import DRAFT7, DRAFT202012
    except ImportError as e:
        report.add("schema-metaschema", "schema", name, "BLOCKED", f"jsonschema/referencing not installed: {e}")
        return
    sch_dir = ext_dir / "schema"
    files = sorted(sch_dir.glob("*.json")) if sch_dir.exists() else []
    docs = {}
    for f in files:
        tgt = f"{name}/schema/{f.name}"
        raw = f.read_bytes()
        try:
            docs[f.name] = json.loads(raw.decode("utf-8"))
            report.add("json-syntax", "syntax", tgt, "PASS", "parses as JSON (UTF-8)")
        except Exception as e:  # noqa: BLE001
            report.add("json-syntax", "syntax", tgt, "FAIL", str(e))
    resources, docs_rel = [], {}
    for n, d in core.items():
        spec = DRAFT202012 if "2020-12" in d.get("$schema", "") else DRAFT7
        resources.append((n, spec.create_resource(d)))
    for n, d in docs.items():
        spec = DRAFT202012 if "2020-12" in d.get("$schema", "") else DRAFT7
        resources.append((n, spec.create_resource(d)))
    # Relative cross-folder references (e.g. ../../MPEG_scene_interactivity/schema/X.schema.json) resolve to
    # existing files inside the same extensions/<PREFIX> tree only; case-sensitive.
    sdir = ext_dir / "schema"
    for n, d in list(docs.items()):
        for ref in _collect_refs(d):
            base = ref.split("#")[0]
            if "/" not in base or base in docs or base.startswith(("http:", "https:")):
                continue
            target = Path(os.path.normpath(os.path.abspath(sdir / base)))
            inside = Path(os.path.normpath(os.path.abspath(ext_dir.parent))) in target.parents
            exact = inside and exists_case_sensitive(target)
            if exact:
                try:
                    td = json.loads(target.read_text(encoding="utf-8"))
                except ValueError:
                    continue
                docs_rel[base] = td
                spec = DRAFT202012 if "2020-12" in td.get("$schema", "") else DRAFT7
                resources.append((base, spec.create_resource(td)))
    registry = Registry().with_resources(resources)
    for n, d in docs.items():
        tgt = f"{name}/schema/{n}"
        cls = jsonschema.validators.validator_for(d, default=jsonschema.Draft7Validator)
        try:
            cls.check_schema(d)
            report.add("schema-metaschema", "schema", tgt, "PASS", f"valid {cls.__name__} schema")
        except jsonschema.SchemaError as e:
            report.add("schema-metaschema", "schema", tgt, "FAIL", e.message)
        refs = sorted(set(_collect_refs(d)))
        unresolved, core_used = [], []
        for ref in refs:
            base, _, frag = ref.partition("#")
            target_doc = d if not base else docs.get(base, docs_rel.get(base, core.get(base)))
            if frag and target_doc is not None and not _pointer_ok(target_doc, frag):
                unresolved.append(ref + " (fragment not found)")
                continue
            if not base:
                continue
            if base in docs or base in docs_rel:
                continue
            if base in core:
                core_used.append(base)
                continue
            unresolved.append(ref)
        if unresolved:
            status = "BLOCKED" if not core and all(r.startswith("glTF") for r in unresolved) else "FAIL"
            report.add("schema-ref-resolution", "schema", tgt, status,
                       ("core schema catalog not loaded; " if status == "BLOCKED" else "") +
                       "unresolved $ref: " + ", ".join(unresolved))
        else:
            report.add("schema-ref-resolution", "schema", tgt, "PASS",
                       f"{len(refs)} $ref resolved" + (f" (core: {', '.join(sorted(set(core_used)))})" if core_used else ""))
        # compile + exercise the validator so that every $ref is actually dereferenced
        if not unresolved:
            try:
                v = cls(d, registry=registry)
                list(v.iter_errors({}))
                list(v.iter_errors({"extensions": {}, "extras": {}}))
                report.add("schema-compiles", "schema", tgt, "PASS", "validator built; $ref targets and fragments resolved")
            except Exception as e:  # noqa: BLE001
                report.add("schema-compiles", "schema", tgt, "FAIL", f"{type(e).__name__}: {e}")


def _pointer_ok(doc, frag: str) -> bool:
    """JSON Pointer fragment ('/a/b') or plain-name anchor ($id/$anchor) exists in doc."""
    if not frag.startswith("/"):
        def anchors(n):
            if isinstance(n, dict):
                for k, v in n.items():
                    if k in ("$anchor", "$id") and isinstance(v, str) and v.lstrip("#") == frag:
                        return True
                    if anchors(v):
                        return True
            elif isinstance(n, list):
                return any(anchors(x) for x in n)
            return False
        return anchors(doc)
    cur = doc
    for part in frag[1:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return False
    return True


def _collect_refs(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "$ref" and isinstance(v, str):
                yield v
            else:
                yield from _collect_refs(v)
    elif isinstance(node, list):
        for x in node:
            yield from _collect_refs(x)


def check_markdown(repo: Path, md: Path, report, online: bool, ext_cache: dict):
    rel = md.relative_to(repo).as_posix()
    content = md.read_text(encoding="utf-8")
    raw = md.read_bytes()
    fmt_issues = []
    if raw.startswith(b"\xef\xbb\xbf"):
        fmt_issues.append("BOM")
    if b"\r\n" in raw:
        fmt_issues.append("CRLF")
    if re.search(rb"[ \t]+\n", raw):
        fmt_issues.append("trailing whitespace")
    report.add("file-format", "syntax", rel, "FAIL" if fmt_issues else "PASS", ", ".join(fmt_issues) or "UTF-8, LF, no trailing ws")
    anchors_cache = {}
    broken, gh_only, external = [], [], []
    for line, link in md_links(content):
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", link):
            if link.startswith(("http://", "https://")):
                external.append((line, link))
            continue
        path_part, _, anchor = link.partition("#")
        target = md if not path_part else (repo / path_part.lstrip("/") if path_part.startswith("/") else md.parent / path_part)
        if not exists_case_sensitive(target):
            broken.append(f"L{line}: {link} (target missing or wrong case)")
            continue
        if anchor and target.suffix == ".md":
            key = target.resolve()
            if key not in anchors_cache:
                anchors_cache[key] = md_anchors(target.read_text(encoding="utf-8"))
            kh, gh = anchors_cache[key]
            if anchor not in kh:
                broken.append(f"L{line}: {link} (anchor not found by Khronos checker)")
            elif anchor not in gh:
                gh_only.append(f"L{line}: {link} (anchor may not resolve on github.com)")
    report.add("md-internal-links", "syntax", rel, "FAIL" if broken else "PASS",
               "; ".join(broken) if broken else "all relative links/anchors resolve (case-sensitive)")
    if gh_only:
        report.add("md-anchor-github", "syntax", rel, "FAIL", "; ".join(gh_only))
    if not external:
        return
    if not online:
        report.add("md-external-links", "syntax", rel, "NOT RUN",
                   f"{len(external)} external link(s) not fetched; rerun with --online")
        return
    bad, refused = [], []
    for line, url in external:
        if url not in ext_cache:
            ext_cache[url] = _http_status(url)
        st = ext_cache[url]
        if isinstance(st, int) and st < 400:
            continue
        if st in (401, 403, 429):  # site refuses automated clients: unverifiable, not broken
            refused.append(f"L{line}: {url} -> {st}")
        else:
            bad.append(f"L{line}: {url} -> {st}")
    ok = len(external) - len(bad) - len(refused)
    report.add("md-external-links", "syntax", rel, "FAIL" if bad else "PASS",
               "; ".join(bad) if bad else f"{ok} external link(s) reachable"
               + (f", {len(refused)} refused automated access (see md-external-links-unverified)" if refused else ""))
    if refused:
        report.add("md-external-links-unverified", "syntax", rel, "BLOCKED",
                   "server refused automated access (verify manually): " + "; ".join(refused))


def _http_status(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "mpeg-ext-validate/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 404):
                continue
            return e.code
        except Exception as e:  # noqa: BLE001
            err = type(e).__name__
    return err


def check_required_sections(md: Path, name: str, report):
    text = md.read_text(encoding="utf-8")
    heads = {h.strip().lower() for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", text, re.M)}
    for sec, pats in (("License", ("license",)), ("IP Status", ("ip status", "intellectual property")),
                      ("Trademarks", ("trademark", "trademarks", "trademark notices"))):
        found = any(any(p in h for p in pats) for h in heads)
        report.add(f"section-{sec.lower().replace(' ', '-')}", "repository", name, "PASS" if found else "FAIL",
                   f"'{sec}' section {'present' if found else 'missing (glTF-Community checklist)'}")
    has_conf = re.search(r"23090-24|conformance|test[- ]vectors|reference software", text, re.I)
    report.add("conformance-reference", "repository", name, "PASS" if has_conf else "FAIL",
               "references ISO/IEC 23090-24 / conformance material" if has_conf else "no conformance/reference-software reference")
    has_viewer = re.search(r"(sample|viewer|test[- ]vector|player)[^#]{0,200}?https?://", text, re.I)
    report.add("sample-and-viewer-links", "repository", name, "PASS" if has_viewer else "FAIL",
               "spec links to externally hosted samples/viewer" if has_viewer
               else "no link to externally hosted sample models and a viewer (glTF-Community checklist)")


def check_spdx_header(md: Path, name: str, expected_license, expected_cr, report):
    head = md.read_text(encoding="utf-8")[:400]
    # REUSE-IgnoreStart
    lic = re.search(r"SPDX-License-Identifier:\s*(\S+)", head)
    cr = re.search(r"SPDX-FileCopyrightText:\s*(.+)", head)
    # REUSE-IgnoreEnd
    if not lic or not cr:
        report.add("spdx-header", "licensing", name, "FAIL", "Markdown file lacks in-file SPDX header")
        return
    msgs, st = [], "PASS"
    if expected_license and lic.group(1) != expected_license:
        st = "FAIL"; msgs.append(f"license {lic.group(1)} != expected {expected_license}")
    if expected_cr and expected_cr not in cr.group(1):
        st = "FAIL"; msgs.append(f"copyright '{cr.group(1).strip()}' lacks '{expected_cr}'")
    report.add("spdx-header", "licensing", name, st, "; ".join(msgs) or f"{lic.group(1)} / {cr.group(1).strip()}")


def check_index(repo: Path, prefix: str, names: list[str], report):
    idx = repo / "extensions" / "README.md"
    if not idx.exists():
        report.add("index-consistency", "repository", "extensions/README.md", "FAIL", "index missing")
        return
    text = idx.read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*\[([A-Za-z0-9_]+)\]\(([^)]+)\)\s*\|", text, re.M)
    listed = {n: link for n, link in rows}
    for n in names:
        if n not in listed:
            report.add("index-row", "repository", n, "FAIL", "no row in extensions/README.md")
        else:
            exp = f"./{prefix}/{n}/README.md"
            report.add("index-row", "repository", n, "PASS" if listed[n] == exp else "FAIL",
                       f"row link {listed[n]}" + ("" if listed[n] == exp else f" (expected {exp})"))
    order = [n for n, _ in rows]
    report.add("index-order", "repository", "extensions/README.md",
               "PASS" if order == sorted(order, key=str.lower) else "FAIL",
               "rows in alphabetical order" if order == sorted(order, key=str.lower)
               else "rows not alphabetical: " + ", ".join(order))


def check_dependencies(name: str, ext_dir: Path, known: set, report, aliases: dict | None = None):
    """Every MPEG_* token must be a registered normative identifier, or the exact (case-sensitive) stem of a
    schema file in this folder (an object schema name such as MPEG_recommendedspatialcomputingconfig).
    Historical aliases are reported with the identifier they stand for; they are never accepted."""
    aliases = aliases or {}
    text = "\n".join(p.read_text(encoding="utf-8") for p in ext_dir.rglob("*") if p.suffix in (".md", ".json"))
    mentioned = {m.split(".")[0] for m in MPEG_NAME_IN_TEXT.findall(text)}
    mentioned = {m.rstrip("_") for m in mentioned} - {name}
    stems = {p.name.split(".")[0] for p in ext_dir.rglob("*.schema.json")}
    bad = []
    known_ci = {k.lower(): k for k in known}
    for m in sorted(mentioned):
        if m in known:
            continue
        if m in aliases:
            bad.append(f"{m} (historical alias of {aliases[m]})")
        elif m.lower() in known_ci:
            bad.append(f"{m} (case variant of {known_ci[m.lower()]})")
        elif m in stems:
            continue  # object schema name of a file in this folder (e.g. MPEG_recommendedspatialcomputingconfig)
        else:
            bad.append(m)
    if not known:
        report.add("dependency-consistency", "repository", name, "BLOCKED", "no registry/known-extension set provided")
    else:
        report.add("dependency-consistency", "repository", name, "FAIL" if bad else "PASS",
                   ("references names that are not registered normative identifiers: " + ", ".join(bad)) if bad
                   else f"referenced MPEG identifiers registered: {', '.join(sorted(mentioned - stems)) or 'none'}")


def json_equal(a, b) -> bool:
    """Semantic JSON equality without Python's bool/int and int/float coercion (true != 1, 1 != 1.0)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(json_equal(x, y) for x, y in zip(a, b))
    return a == b


def transform_scope_ok(t) -> bool:
    return bool(t.get("files"))


def apply_transforms(text: str, dest: str, changes: dict, applied: dict) -> str:
    """Replay the documented intentional modifications (changes YAML) on source text."""
    import fnmatch
    for t in changes.get("transforms", []):
        if not any(fnmatch.fnmatchcase(dest, g) for g in t.get("files") or []):  # no files => applies nowhere (reported)
            continue
        kind = t.get("type", "regex")
        if kind == "regex":
            new, n = re.subn(t["pattern"], t["replacement"], text, flags=re.M)
        elif kind == "prepend":
            new, n = t["text"] + text, 1
        elif kind == "append":
            new, n = text.rstrip("\n") + "\n" + t["text"], 1
        elif kind == "replace":  # literal, all occurrences
            n = text.count(t["old"])
            new = text.replace(t["old"], t["new"])
        elif kind == "insert_before_line":  # exact line, k-th occurrence (1-based)
            lines = text.split("\n")
            hits = [i for i, ln in enumerate(lines) if ln == t["line"]]
            k = t.get("occurrence", 1)
            if len(hits) >= k:
                lines.insert(hits[k - 1], t["text"])
                new, n = "\n".join(lines), 1
            else:
                new, n = text, 0
        else:
            raise ValueError(f"unknown transform type {kind}")
        if n:
            applied.setdefault(t["id"], []).append((dest, n))
        text = new
    return text


def check_equivalence(repo: Path, manifest: list, changes: dict, report, source_repo=None):
    """Compare each destination file with its pinned source.

    JSON: parsed objects must be equal (semantic equivalence) - any difference FAILs.
    Markdown: source -> EOL/trailing-whitespace normalization -> every documented
    transform of the changes YAML is replayed; the result must equal the
    destination exactly. Residual differences are unexplained modifications.
    """
    applied: dict = {}
    for row in manifest:
        dst = repo / row["destination"]
        tgt = row["destination"]
        if not exists_case_sensitive(dst):
            report.add("source-equivalence", "equivalence", tgt, "FAIL", "destination missing (or differs in case)")
            continue
        try:
            src_b = git(source_repo or row["source_repo_path"], "show", f"{row['commit']}:{row['source_path']}")
        except Exception as e:  # noqa: BLE001
            report.add("source-equivalence", "equivalence", tgt, "BLOCKED", f"source not readable: {e}")
            continue
        if sha256(src_b) != row["source_sha256"]:
            report.add("source-pin", "equivalence", tgt, "FAIL", "source content differs from manifest hash")
            continue
        dst_b = dst.read_bytes()
        if not tgt.endswith((".json", ".md")):
            report.add("source-equivalence", "equivalence", tgt, "PASS" if src_b == dst_b else "FAIL",
                       "binary file byte-identical" if src_b == dst_b else "binary file differs from source")
            continue
        if tgt.endswith(".json"):
            import fnmatch
            schema_fixes = [x for x in changes.get("transforms", []) if x.get("schema")
                            and any(fnmatch.fnmatchcase(tgt, g) for g in x.get("files") or [])]
            if schema_fixes:
                # Documented schema correction (class A/B/C): replay on the source text, then compare parsed JSON.
                exp_txt = apply_transforms(normalize_text(src_b), tgt, {"transforms": schema_fixes}, applied)
                try:
                    same = json_equal(json.loads(exp_txt), json.loads(dst_b))
                    why = ""
                except ValueError as e:
                    same, why = False, f" (not valid JSON after replay: {e})"
                ids = ",".join(f"{x['id']}[{x.get('category', '?')}]" for x in schema_fixes)
                report.add("source-equivalence", "equivalence", tgt, "PASS" if same else "FAIL",
                           (f"JSON == source + documented schema correction(s) {ids}; independent review required"
                            if same else f"JSON differs from source + documented schema correction(s) {ids}{why}"))
                continue
            try:
                same = json_equal(json.loads(src_b), json.loads(dst_b))
            except ValueError:
                same = normalize_text(src_b) == normalize_text(dst_b)
                report.add("source-equivalence", "equivalence", tgt, "PASS" if same else "FAIL",
                           "source is not valid JSON; text identical after EOL/whitespace normalization"
                           if same else "source is not valid JSON and text differs")
                continue
            report.add("source-equivalence", "equivalence", tgt, "PASS" if same else "FAIL",
                       ("JSON semantically identical" + (" (byte-identical)" if src_b == dst_b else " (whitespace/EOL only)"))
                       if same else "JSON content differs from source")
            continue
        expected = normalize_text(apply_transforms(normalize_text(src_b), tgt, changes, applied).encode("utf-8"))
        actual = normalize_text(dst_b)
        if expected == actual:
            report.add("source-equivalence", "equivalence", tgt, "PASS",
                       "destination == source + normalization + documented transforms "
                       + ",".join(sorted(k for k, v in applied.items() if any(d == tgt for d, _ in v))))
        else:
            diff = [l for l in difflib.unified_diff(expected.split("\n"), actual.split("\n"), lineterm="", n=0)
                    if l[:1] in "+-" and not l.startswith(("+++", "---"))]
            report.add("source-equivalence", "equivalence", tgt, "FAIL",
                       f"{len(diff)} unexplained line(s): " + " | ".join(x[:120] for x in diff[:6]))
    import fnmatch
    dests = [r["destination"] for r in manifest]
    for t in changes.get("transforms", []):
        if not transform_scope_ok(t):
            report.add("transform-count", "equivalence", t["id"], "FAIL", "transform has no 'files' scope")
            continue
        if not any(fnmatch.fnmatchcase(d, g) for d in dests for g in t["files"]):
            continue  # out of scope for this run (--only)
        hits = applied.get(t["id"], [])
        exp = t.get("expected_total")
        tot = sum(n for _, n in hits)
        if exp is None:
            report.add("transform-count", "equivalence", t["id"], "FAIL", f"{t['id']}: no expected_total recorded (applied {tot})")
        elif tot == 0:
            report.add("transform-count", "equivalence", t["id"], "FAIL", f"{t['id']} never applied; expected {exp}")
        else:
            report.add("transform-count", "equivalence", t["id"], "PASS" if tot == exp else "FAIL",
                       f"{t['id']} applied {tot} time(s) in {len(hits)} file(s); expected {exp}")
    return


# ---------------------------------------------------------------- tools
def run_precommit(repo: Path, report):
    exe = [sys.executable, "-m", "pre_commit"]
    tmp = Path(tempfile.mkdtemp(prefix="pc-"))
    try:
        dst = tmp / "repo"
        subprocess.check_call(["git", "clone", "-q", "--no-hardlinks", str(repo), str(dst)])
        # copy uncommitted working-tree state so that the check reflects what is on disk
        for p in subprocess.check_output(["git", "-C", str(repo), "ls-files", "-mo", "--exclude-standard"]).decode().split("\n"):
            if p and (repo / p).is_file():
                (dst / p).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(repo / p, dst / p)
        subprocess.check_call(["git", "-C", str(dst), "add", "-A"])
        before = subprocess.check_output(["git", "-C", str(dst), "status", "--porcelain"]).decode()
        env = {**__import__("os").environ, "PYTHONUTF8": "1"}
        r = subprocess.run(exe + ["run", "--all-files"], cwd=dst, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        out = (r.stdout + r.stderr).strip()
        after = subprocess.check_output(["git", "-C", str(dst), "status", "--porcelain"]).decode()
        changed = "" if after == before else after.strip()
        st = "PASS" if r.returncode == 0 and not changed else "FAIL"
        report.add("khronos-pre-commit", "syntax", "repository", st,
                   "pre-commit run --all-files passed" if st == "PASS" else (out[-1500:] + ("\nmodified: " + changed if changed else "")))
    except FileNotFoundError as e:
        report.add("khronos-pre-commit", "syntax", "repository", "BLOCKED", f"pre-commit unavailable: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_reuse(repo: Path, prefix: str, expected_license, expected_cr, report):
    env = {**__import__("os").environ, "PYTHONUTF8": "1"}
    r = subprocess.run([sys.executable, "-m", "reuse", "lint"], cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    if "No module named reuse" in r.stderr:
        report.add("reuse-lint", "licensing", "repository", "BLOCKED", "reuse not installed")
        return
    report.add("reuse-lint", "licensing", "repository", "PASS" if r.returncode == 0 else "FAIL",
               "REUSE 3.3 metadata check passed (not a licensing clearance; docs/licensing.md 5.3)"
               if r.returncode == 0 else r.stdout[-1500:])
    s = subprocess.run([sys.executable, "-m", "reuse", "spdx"], cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    files, cur = {}, None
    for line in s.stdout.splitlines():
        if line.startswith("FileName: "):
            cur = line[len("FileName: "):].replace("\\", "/")
            cur = cur[2:] if cur.startswith("./") else cur
            files[cur] = {"lic": [], "cr": []}
        elif cur and line.startswith("LicenseInfoInFile: "):
            files[cur]["lic"].append(line.split(": ", 1)[1])
        elif cur and line.startswith("FileCopyrightText: "):
            files[cur]["cr"].append(line.split(": ", 1)[1].replace("<text>", "").replace("</text>", ""))
    ours = {k: v for k, v in files.items() if k.startswith(f"extensions/{prefix}/")}
    if not ours:
        report.add("license-coverage", "licensing", f"extensions/{prefix}", "SKIP", "no files under the prefix folder")
        return
    wrong = []
    for f, v in sorted(ours.items()):
        lic_ok = not expected_license or v["lic"] == [expected_license]
        cr_ok = not expected_cr or any(expected_cr in c for c in v["cr"])
        khronos = any("Khronos" in c for c in v["cr"])
        if not lic_ok or not cr_ok or khronos:
            wrong.append(f"{f}: {v['lic']} / {[c[:60] for c in v['cr']]}")
    report.add("license-coverage", "licensing", f"extensions/{prefix}", "FAIL" if wrong else "PASS",
               ("files resolve to unexpected license/copyright: " + "; ".join(wrong[:8])) if wrong
               else f"{len(ours)} files resolve to {expected_license} / {expected_cr}",
               evidence={k: v for k, v in sorted(ours.items())})


# ---------------------------------------------------------------- main
def load_yaml(path):
    if not path:
        return {}
    import yaml
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--prefix", default="MPEG")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--gltf-repo", type=Path)
    ap.add_argument("--gltf-commit")
    ap.add_argument("--source-manifest", type=Path)
    ap.add_argument("--source-repo", type=Path, help="local clone holding the manifest commits (overrides manifest paths)")
    ap.add_argument("--changes", type=Path)
    ap.add_argument("--registry", type=Path)
    ap.add_argument("--naming-exceptions", type=Path, help="YAML map name -> rationale (exception candidate), or name -> {accepted: true, basis: ...}")
    ap.add_argument("--expected-license")
    ap.add_argument("--expected-copyright")
    ap.add_argument("--online", action="store_true")
    ap.add_argument("--run-precommit", action="store_true")
    ap.add_argument("--run-reuse", action="store_true")
    ap.add_argument("--base", help="git ref the branch is built on; changes outside the allowed paths FAIL")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)

    rep = Report()
    repo = a.repo.resolve()
    pdir = repo / "extensions" / a.prefix
    # Folder names from the committed git tree (case-preserving; the Windows/macOS working tree is not).
    lt = subprocess.run(["git", "-C", str(repo), "ls-tree", "-d", "--name-only", f"HEAD:extensions/{a.prefix}"],
                        capture_output=True, text=True, encoding="utf-8")
    all_names = sorted(x for x in lt.stdout.splitlines() if x) if lt.returncode == 0 else []
    names = [n for n in all_names if n in a.only] if a.only else list(all_names)
    tree_files = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", "HEAD"],
                                capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    core = load_core_schemas(a, rep)
    registry = load_yaml(a.registry)
    # Known names are the registered normative identifiers only: never folder names, entry labels or aliases.
    known = {e["identifier"] for e in registry.get("extensions", [])} if registry else set()
    aliases = {a_.split(" ")[0]: e["identifier"] for e in (registry or {}).get("extensions", []) for a_ in e.get("aliases", [])}
    exceptions = load_yaml(a.naming_exceptions)
    ext_cache = {}
    seen = {}
    for n in names:
        d = pdir / n
        check_files(d, n, rep)
        check_naming(d, n, a.prefix, exceptions, rep)
        check_json_and_schema(d, n, core, rep)
        for md in sorted(d.rglob("*.md")):
            check_markdown(repo, md, rep, a.online, ext_cache)
            check_spdx_header(md, md.relative_to(repo).as_posix(), a.expected_license, a.expected_copyright, rep)
        if (d / "README.md").exists():
            check_required_sections(d / "README.md", n, rep)
        check_dependencies(n, d, known, rep, aliases)
    # Repository-level checks always cover every folder of the prefix, regardless of --only.
    for n in all_names:
        seen.setdefault(n.lower(), []).append(n)
    dup = {k: v for k, v in seen.items() if len(v) > 1}
    rep.add("duplicate-identifiers", "repository", f"extensions/{a.prefix}", "FAIL" if dup else "PASS",
            ("case-insensitive duplicates: " + str(dup)) if dup else f"{len(all_names)} unique extension folders")
    by_ci = {}
    for f in tree_files:
        by_ci.setdefault(f.lower(), set()).add(f)
    coll = sorted(sorted(v) for v in by_ci.values() if len(v) > 1 and any(x.startswith(f"extensions/{a.prefix}/") for x in v))
    rep.add("path-case-collision", "repository", f"extensions/{a.prefix}", "FAIL" if coll else "PASS",
            ("paths differing only in case: " + str(coll)) if coll else "no case-only path collisions")
    check_index(repo, a.prefix, all_names, rep)
    if registry:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from registry_report import map_folder  # same mapping rule as the registry check
        problems = []
        for n in all_names:
            entry, why = map_folder(registry, n)
            if entry is None:
                problems.append(why)
        rep.add("registry-completeness", "repository", "registry", "FAIL" if problems else "PASS",
                "; ".join(problems) if problems else f"each of {len(all_names)} folder(s) maps to exactly one registry entry by normative identifier")
    else:
        rep.add("registry-completeness", "repository", "registry", "NOT RUN", "no --registry given")
    if a.source_manifest:
        manifest = json.loads(a.source_manifest.read_text(encoding="utf-8"))
        if a.only:
            manifest = [m for m in manifest if any(f"/{n}/" in m["destination"] for n in a.only)]
        check_equivalence(repo, manifest, load_yaml(a.changes), rep, a.source_repo)
        listed = {m["destination"] for m in manifest}
        # extension-local REUSE.toml files are packaging metadata generated by tools/reuse_local.py and
        # checked by reuse-layout; they have no source in the pinned specification repository
        extra = [f for f in tree_files if any(f.startswith(f"extensions/{a.prefix}/{n}/") for n in names)
                 and f not in listed and f not in {f"extensions/{a.prefix}/{n}/REUSE.toml" for n in names}]
        rep.add("manifest-completeness", "equivalence", f"extensions/{a.prefix}", "FAIL" if extra else "PASS",
                ("files not in the source manifest: " + ", ".join(extra)) if extra
                else f"every committed file of {len(names)} folder(s) is in the source manifest")
    else:
        rep.add("source-equivalence", "equivalence", "all", "NOT RUN", "no --source-manifest given")
    if a.base:
        changed = subprocess.run(["git", "-C", str(repo), "diff", "--name-only", f"{a.base}..HEAD"],
                                 capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
        allowed = lambda f: (f in ("extensions/README.md", "REUSE.toml") or f.startswith("LICENSES/")
                             or any(f.startswith(f"extensions/{a.prefix}/{n}/") for n in all_names))
        outside = [f for f in changed if not allowed(f)]
        rep.add("change-scope", "repository", f"{a.base}..HEAD", "FAIL" if outside else "PASS",
                ("changes outside extensions/<prefix>, index, REUSE.toml, LICENSES/: " + ", ".join(outside)) if outside
                else f"{len(changed)} changed path(s), all within the allowed scope")
        rep.add("root-reuse-unchanged", "licensing", "REUSE.toml",
                "FAIL" if "REUSE.toml" in changed else "PASS",
                "the repository-level REUSE.toml is changed; use extension-local REUSE.toml files (tools/reuse_local.py)"
                if "REUSE.toml" in changed else "the repository-level REUSE.toml is unchanged")
    else:
        rep.add("change-scope", "repository", "repository", "NOT RUN", "use --base <ref>")
    if a.run_precommit:
        try:
            run_precommit(repo, rep)
        except Exception as e:  # noqa: BLE001  e.g. case-colliding paths on a case-insensitive file system
            rep.add("khronos-pre-commit", "syntax", "repository", "FAIL", f"pre-commit could not run: {type(e).__name__}: {e}")
    else:
        rep.add("khronos-pre-commit", "syntax", "repository", "NOT RUN", "use --run-precommit")
    # Extension-local REUSE.toml layout (Khronos review guidance on glTF-Community PR 14, still under
    # discussion there): one REUSE.toml per extension folder, the repository-level file untouched. Static
    # file check, so it always runs (reuse lint does not notice a missing folder file: the schemas would
    # silently fall back to the repository default).
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import reuse_local
        problems = reuse_local.check(repo, a.prefix)
        if problems == [f"no folders under extensions/{a.prefix}/"]:
            rep.add("reuse-layout", "licensing", f"extensions/{a.prefix}", "NOT RUN", "no extension folders to check")
            problems = None
        if problems is not None:
            rep.add("reuse-layout", "licensing", f"extensions/{a.prefix}", "FAIL" if problems else "PASS",
                    "; ".join(problems[:8]) if problems
                    else "every extension folder carries its own REUSE.toml; the repository REUSE.toml names no vendor path")
    except Exception as e:  # noqa: BLE001
        rep.add("reuse-layout", "licensing", f"extensions/{a.prefix}", "FAIL", f"layout check could not run: {type(e).__name__}: {e}")
    if a.run_reuse:
        try:
            run_reuse(repo, a.prefix, a.expected_license, a.expected_copyright, rep)
        except Exception as e:  # noqa: BLE001
            rep.add("reuse-lint", "licensing", "repository", "FAIL", f"reuse could not run: {type(e).__name__}: {e}")
    else:
        rep.add("reuse-lint", "licensing", "repository", "NOT RUN", "use --run-reuse")
    rep.add("runtime-conformance", "runtime", "all", "NOT RUN",
            "runtime conformance requires ISO/IEC 23090-24 reference software and test vectors; "
            "schema validity does not establish conformance")

    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    branch = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = dict(tool="mpeg_ext_validate.py", generated=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                repo=str(repo), branch=branch, commit=head, prefix=a.prefix, extensions=names, base=a.base,
                validator_commit=subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "HEAD"],
                                                capture_output=True, text=True).stdout.strip(),
                registry_sha256=sha256(a.registry.read_bytes()) if a.registry else None,
                gltf_core=a.gltf_commit, online=a.online, counts=rep.counts())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.with_suffix(".json").write_text(json.dumps(dict(meta=meta, results=rep.results), indent=2) + "\n", encoding="utf-8", newline="\n")
    lines = [f"# Validation report — {branch} @ {head[:12]}", "",
             f"Generated {meta['generated']} by `tools/mpeg_ext_validate.py`. Extensions: {', '.join(names) or 'none'}.", "",
             "| Status | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rep.counts().items()] + [
             "", "Levels: syntax, schema, equivalence, repository, licensing are static checks. "
             "`runtime` conformance is not established by this tool. Licensing checks verify copyright and licence "
             "metadata only; a PASS is not a licensing or legal clearance (docs/licensing.md 5.3).", "",
             "| Check | Level | Target | Status | Detail |", "|---|---|---|---|---|"]
    order = {s: i for i, s in enumerate(("FAIL", "BLOCKED", "NOT RUN", "SKIP", "PASS"))}
    for r in sorted(rep.results, key=lambda r: (order[r["status"]], r["check"], r["target"])):
        msg = r["message"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {r['check']} | {r['level']} | {r['target']} | {r['status']} | {msg[:400]} |")
    a.out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    c = rep.counts()
    print(" ".join(f"{k}={v}" for k, v in c.items()))
    return 1 if c["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
