# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Regression tests for the tools: each test is a probe that an earlier version passed wrongly.

    python -I -m unittest discover -s tools/tests -v
"""
import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import mpeg_ext_validate as mv  # noqa: E402
import registry_report as rr  # noqa: E402


class JsonEquality(unittest.TestCase):
    def test_bool_is_not_int(self):
        self.assertFalse(mv.json_equal({"a": True}, {"a": 1}))
        self.assertFalse(mv.json_equal([0], [False]))

    def test_int_is_not_float(self):
        self.assertFalse(mv.json_equal({"m": 1}, {"m": 1.0}))

    def test_key_order_irrelevant(self):
        self.assertTrue(mv.json_equal(json.loads('{"a":1,"b":[true]}'), json.loads('{"b":[true],"a":1}')))


class RegistryIdentifiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = rr.load(TOOLS.parent / "registry/extensions.yaml")

    def test_typo_in_identifier_fails(self):
        doc = copy.deepcopy(self.doc)
        e = next(x for x in doc["extensions"] if x["identifier"] == "MPEG_mesh_linking")
        e["identifier"] = e["name"] = "MPEG_mesh_linkng"
        e["community"]["path"] = "extensions/MPEG/MPEG_mesh_linkng"
        self.assertTrue(any("not normative" in m for m in rr.check_model(doc)))

    def test_deleted_identifier_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["extensions"] = [x for x in doc["extensions"] if x["identifier"] != "MPEG_material_stereo"]
        self.assertTrue(any("without an extension entry" in m for m in rr.check_model(doc)))

    def test_dangling_replaced_by_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["retired_ids"][0]["replaced_by"] = [999]
        self.assertTrue(any("replaced_by 999" in m for m in rr.check_model(doc)))

    def test_feature_group_case_variant_fails(self):
        doc = copy.deepcopy(self.doc)
        doc["extensions"][0]["feature_group"] = "mpeg_media"
        self.assertTrue(any("case variant" in m for m in rr.check_model(doc)))

    def test_pending_decision_blocks_readiness(self):
        e = next(x for x in self.doc["extensions"] if x["identifier"] == "MPEG_gaussian_splatting_transport")
        state, gaps = rr.readiness(e)
        self.assertEqual(state, "INCOMPLETE")
        self.assertTrue(any(g.startswith("decision pending") for g in gaps))


class Dependencies(unittest.TestCase):
    def run_dep(self, text, stems=()):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "MPEG_haptic"
            (d / "schema").mkdir(parents=True)
            (d / "README.md").write_text(text, encoding="utf-8")
            for s in stems:
                (d / "schema" / f"{s}.schema.json").write_text("{}", encoding="utf-8")
            rep = mv.Report()
            mv.check_dependencies("MPEG_haptic", d, {"MPEG_haptic", "MPEG_media"}, rep, {"MPEG_haptics": "MPEG_haptic"})
            return rep.results[0]

    def test_alias_fails_even_with_matching_schema_stem(self):
        r = self.run_dep("see MPEG_haptics here", stems=["MPEG_haptics"])
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("historical alias", r["message"])

    def test_case_variant_fails_even_with_matching_schema_stem(self):
        r = self.run_dep("see MPEG_Media here", stems=["MPEG_Media"])
        self.assertEqual(r["status"], "FAIL")


class Transforms(unittest.TestCase):
    def test_transform_without_files_applies_nowhere(self):
        applied = {}
        out = mv.apply_transforms("abc", "x/README.md", {"transforms": [{"id": "t", "type": "replace", "old": "a", "new": "b"}]}, applied)
        self.assertEqual(out, "abc")
        self.assertEqual(applied, {})

    def test_scope_is_case_sensitive(self):
        applied = {}
        ch = {"transforms": [{"id": "t", "type": "replace", "old": "a", "new": "b", "files": ["x/readme.md"]}]}
        self.assertEqual(mv.apply_transforms("abc", "x/README.md", ch, applied), "abc")


class Fragments(unittest.TestCase):
    def test_pointer(self):
        doc = {"definitions": {"a": {"type": "object"}}, "x": [{"$anchor": "here"}]}
        self.assertTrue(mv._pointer_ok(doc, "/definitions/a"))
        self.assertFalse(mv._pointer_ok(doc, "/definitions/b"))
        self.assertTrue(mv._pointer_ok(doc, "here"))
        self.assertFalse(mv._pointer_ok(doc, "nowhere"))


class CoordinatorActionsNesting(unittest.TestCase):
    """docs/status/coordinator-actions.md: the actions of an extension are nested under it on GitHub and on the site."""

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            rr.gen(rr.load(TOOLS.parent / "registry/extensions.yaml"), Path(d))
            cls.text = (Path(d) / "coordinator-actions.md").read_text(encoding="utf-8")

    def test_actions_are_indented_by_four_spaces(self):
        items = [ln for ln in self.text.splitlines() if ln.lstrip().startswith("- ") and not ln.startswith("- ")]
        self.assertTrue(items)
        for ln in items:
            self.assertTrue(ln.startswith("    - ") and not ln.startswith("     "), repr(ln))

    def test_site_renderer_nests_the_actions_under_the_extension(self):
        try:
            import markdown  # noqa: F401
        except ImportError:
            self.skipTest("preview dependency (tools/requirements-preview.txt) not installed")
        import preview
        html = preview.renderer().convert(self.text)  # the renderer of the site build, not a copy of its settings
        depth, items = 0, {1: 0, 2: 0}
        for tag in re.findall(r"</?ul>|<li>", html):
            depth += {"<ul>": 1, "</ul>": -1}.get(tag, 0)
            if tag == "<li>":
                items[depth] = items.get(depth, 0) + 1
        self.assertEqual(items[1], self.text.count("\n- **"), "one top-level item per extension")
        self.assertEqual(items[2], len([ln for ln in self.text.splitlines() if ln.startswith("    - ")]),
                         "every action is an item of the nested list under its extension")


if __name__ == "__main__":
    unittest.main()
