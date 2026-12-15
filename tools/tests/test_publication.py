# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Tests for publication eligibility (docs/publication.md), the restricted-record overlay,
the publication gate and the format check. Only a synthetic restricted record is used;
its identifier MPEG_example_restricted is fictitious.

    python -I -m unittest discover -s tools/tests -v
"""
import copy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import check_format as cf  # noqa: E402
import check_reuse as cr  # noqa: E402
import publication_check as pc  # noqa: E402
import registry_report as rr  # noqa: E402

FAKE = "MPEG_example_restricted"
RECORD_KEY = "restricted_" + "record_version"  # assembled so that this file carries no record marker
WITHHELD = "a withheld fictitious value; second fictitious clause part"


def synthetic_restricted(doc):
    """A restricted record with one fictitious restricted entry and one withheld field."""
    e = copy.deepcopy(next(x for x in doc["extensions"] if x["identifier"] == "MPEG_material_stereo"))
    e.update(id=900, name=FAKE, identifier=FAKE, aliases=[], dependencies=[], supersedes=[], superseded_by=[])
    e["community"]["path"] = f"extensions/MPEG/{FAKE}"
    e["publication"] = dict(eligibility="restricted", identifier_basis="none", reference=None,
                            unpublished_source="fictitious amendment", withheld=[],
                            release_condition="fictitious publication")
    return {
        RECORD_KEY: 1,
        "normative_identifiers": [FAKE],
        "restricted_terms": ["fictitious restricted phrase"],
        "entries": [e],
        "withheld_fields": [{"id": x["id"], "identifier": x["identifier"],
                             "fields": {f: WITHHELD for f in x["publication"]["withheld"]},
                             "public_values": {f: rr._get(x, f) for f in x["publication"]["withheld"]}}
                            for x in doc["extensions"] if x["publication"]["withheld"]],
    }


class PublicRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = rr.load(TOOLS.parent / "registry/extensions.yaml")

    def test_public_register_is_eligible(self):
        self.assertEqual(rr.check_publication(self.doc), [])

    def test_every_entry_public_with_basis(self):
        for e in self.doc["extensions"]:
            p = e["publication"]
            self.assertEqual(p["eligibility"], "public", e["id"])
            self.assertIn(p["identifier_basis"], rr.PUBLIC_BASES, e["id"])
            self.assertTrue(p["reference"], e["id"])

    def test_restricted_entry_in_public_register_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["extensions"][0]["publication"]["eligibility"] = "restricted"
        self.assertTrue(any("only 'public' entries" in m for m in rr.check_publication(doc)))

    def test_missing_reference_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["extensions"][0]["publication"]["reference"] = None
        self.assertTrue(any("needs identifier_basis" in m for m in rr.check_publication(doc)))

    def test_withheld_without_release_condition_fails(self):
        doc = copy.deepcopy(self.doc)
        e = next(x for x in doc["extensions"] if x["publication"]["withheld"])
        e["publication"]["release_condition"] = None
        self.assertTrue(any("release_condition" in m for m in rr.check_publication(doc)))

    def test_schema_requires_publication(self):
        doc = copy.deepcopy(self.doc)
        del doc["extensions"][0]["publication"]
        self.assertTrue(any("publication" in m for m in rr.validate(doc)))


class RestrictedOverlay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        cls.rec = synthetic_restricted(cls.doc)

    def test_overlay_valid_and_merged(self):
        self.assertEqual(rr.validate(self.doc, self.rec), [])
        m = rr.merge_restricted(self.doc, self.rec)
        self.assertIn(FAKE, rr.extension_entries(m))
        stereo = next(x for x in m["extensions"] if x["identifier"] == "MPEG_material_stereo")
        for f in stereo["publication"]["withheld"]:
            self.assertEqual(rr._get(stereo, f), WITHHELD)
        self.assertNotIn(FAKE, rr.extension_entries(self.doc))  # public document untouched

    def test_undeclared_restricted_identifier_fails(self):
        rec = copy.deepcopy(self.rec)
        rec["normative_identifiers"] = []
        self.assertTrue(any("not declared" in m for m in rr.validate(self.doc, rec)))

    def test_restricted_entry_must_be_restricted(self):
        rec = copy.deepcopy(self.rec)
        rec["entries"][0]["publication"]["eligibility"] = "public"
        self.assertTrue(any("must be 'restricted'" in m for m in rr.validate(self.doc, rec)))

    def test_withheld_field_mismatch_fails(self):
        rec = copy.deepcopy(self.rec)
        rec["withheld_fields"][0]["fields"] = {}
        self.assertTrue(rr.validate(self.doc, rec))

    def test_internal_views_not_written_into_repository(self):
        with tempfile.TemporaryDirectory() as td:
            rp = Path(td) / "x.restricted.yaml"
            rp.write_text(yaml.safe_dump(self.rec), encoding="utf-8", newline="\n")
            for out in (None, TOOLS.parent, TOOLS.parent / "docs/status"):
                args = [] if out is None else ["--out", str(out)]
                r = subprocess.run([sys.executable, "-I", str(TOOLS / "registry_report.py"), "--restricted", str(rp), *args],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (out, r.stdout + r.stderr))
            out = Path(td) / "views"
            r = subprocess.run([sys.executable, "-I", str(TOOLS / "registry_report.py"), "--restricted", str(rp),
                                "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            text = (out / "extension-status.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith(rr.INTERNAL_HDR))
            self.assertIn(FAKE, text)
            self.assertNotIn(b"\r\n", (out / "extension-status.md").read_bytes())


@unittest.skipUnless(shutil.which("git"), "git not available")
class Gate(unittest.TestCase):
    """publication_check and check_format on a throw-away git repository."""

    def make_repo(self, td, files):
        root = Path(td)
        (root / "registry").mkdir()
        shutil.copy(TOOLS.parent / "registry/extensions.yaml", root / "registry/extensions.yaml")
        for rel, data in files.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
        return root

    def test_clean_tree_passes(self):
        doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {"docs/a.md": b"public text\n"})
            self.assertEqual(pc.scan(root, synthetic_restricted(doc)), [])

    def test_leak_is_found_and_not_echoed(self):
        doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {"docs/a.md": f"see {FAKE.lower()}\n".encode(),
                                       "docs/b.md": b"A Fictitious Restricted Phrase\n",
                                       "restricted/x.yaml": b"x: 1\n"})
            f = pc.scan(root, synthetic_restricted(doc))
            files = {rel for rel, _ in f}
            self.assertEqual(files, {"docs/a.md", "docs/b.md", "restricted/x.yaml"})
            self.assertFalse(any(FAKE.lower() in msg.lower() or "fictitious" in msg for _, msg in f))

    def test_bypass_variants_found(self):
        doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        rec = synthetic_restricted(doc)
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {
                "docs/wrapped.md": b"a withheld\nfictitious   value\n",
                "docs/escaped.md": b"MPEG\\_example\\_restricted\n",
                "docs/json.json": b'{"x": "MPEG_example_restr\\u0069cted"}\n',
                "docs/part.md": b"see second fictitious clause part\n",
                "docs/utf16.md": "MPEG_example_restricted\n".encode("utf-16"),
                f"docs/{FAKE}.md": b"ok\n",
                "docs/record.json": ('{"' + RECORD_KEY + '": 1}\n').encode()})
            got = {rel for rel, _ in pc.scan(root, rec)}
            for rel in ("docs/wrapped.md", "docs/escaped.md", "docs/json.json", "docs/part.md", "docs/utf16.md",
                        f"path docs/{FAKE}.md", "docs/record.json"):
                self.assertIn(rel, got)

    def test_changed_public_value_of_withheld_field_fails(self):
        doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        rec = synthetic_restricted(doc)
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {})
            p = root / "registry/extensions.yaml"
            d = rr.load(p)
            e = next(x for x in d["extensions"] if x["publication"]["withheld"])
            rr._put(e, e["publication"]["withheld"][0], WITHHELD)
            p.write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8", newline="\n")
            self.assertTrue(any("differs from the approved value" in m for _, m in pc.scan(root, rec)))

    def test_commit_messages_scanned(self):
        doc = rr.load(TOOLS.parent / "registry/extensions.yaml")
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {})
            subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-q", "-m", f"add {FAKE}"], check=True)
            f = pc.scan(root, synthetic_restricted(doc), commits="HEAD")
            self.assertTrue(any(w.startswith("commit ") for w, _ in f))

    def test_format_base_equal_head_is_an_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {"docs/a.md": b"a \n"})
            subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-q", "-m", "x"], check=True)
            r = subprocess.run([sys.executable, "-I", str(TOOLS / "check_format.py"), "--root", str(root), "--base", "HEAD"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout)

    def test_internal_view_marker_found_without_record(self):
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {"docs/status/x.md": rr.INTERNAL_HDR.encode()})
            self.assertTrue(any("marker" in msg for _, msg in pc.scan(root)))

    def test_format_check(self):
        with tempfile.TemporaryDirectory() as td:
            root = self.make_repo(td, {"docs/ok.md": b"a\nb\n", "docs/crlf.md": b"a\r\nb\r\n",
                                       "docs/ws.md": b"a \n", "docs/eof.md": b"a",
                                       "MPEG_x/README.md": b"upstream \r\n"})
            subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-q", "-m", "base", "--", "MPEG_x/README.md"], check=True)
            (root / "MPEG_new.md").write_bytes(b"new top-level file \n")
            subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
            got = {(rel, msg.split(": ")[-1]) for rel, msg in cf.check(root, "HEAD")}
            self.assertIn(("MPEG_new.md", "trailing whitespace"), got)
            self.assertIn(("docs/crlf.md", "CRLF line ending"), got)
            self.assertIn(("docs/ws.md", "trailing whitespace"), got)
            self.assertIn(("docs/eof.md", "no final newline"), got)
            self.assertFalse(any(rel in ("docs/ok.md", "MPEG_x/README.md") for rel, _ in got))

    def test_reuse_ignore_regions_counted(self):
        start, end = "REUSE-" "IgnoreStart", "REUSE-" "IgnoreEnd"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "a.md").write_text(f"head\n<!-- {start} -->\nq1\nq2\n<!-- {end} -->\ntail\n", encoding="utf-8")
            (root / "b.md").write_text("no markers\n", encoding="utf-8")
            (root / "c.bin").write_bytes(b"\xff\xfe\x00")
            self.assertEqual(cr.ignored_lines(root, "a.md"), 2)
            self.assertEqual(cr.ignored_lines(root, "b.md"), 0)
            self.assertEqual(cr.ignored_lines(root, "c.bin"), 0)
            (root / "u16.md").write_bytes(f"<!-- {start} -->\nq\n<!-- {end} -->\n".encode("utf-16"))
            (root / "l1.md").write_bytes(f"caf\xe9\n# {start}\nq\n# {end}\n".encode("latin-1"))
            (root / "one.md").write_text(f"<!-- {start} x {end} -->\nafter\n", encoding="utf-8")
            self.assertEqual(cr.ignored_lines(root, "u16.md"), 1)
            self.assertEqual(cr.ignored_lines(root, "l1.md"), 1)
            self.assertEqual(cr.ignored_lines(root, "one.md"), 0)

    def test_reuse_check_states_it_is_not_a_clearance(self):
        src = (TOOLS / "check_reuse.py").read_text(encoding="utf-8")
        self.assertIn("not a licensing clearance", src)
        self.assertNotIn("REUSE-" "Ignore", src)


if __name__ == "__main__":
    unittest.main()
