# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Tests for validator paths used by split/proposal branches: relative cross-folder $ref resolution
(case-sensitive, confined to the prefix tree) and replay of documented schema corrections.

    python -I -m unittest discover -s tools/tests -v
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import mpeg_ext_validate as mv  # noqa: E402

PRIM = {"$schema": "http://json-schema.org/draft-07/schema", "title": "p", "type": "object"}


def node_schema(ref):
    return {"$schema": "http://json-schema.org/draft-07/schema", "title": "n", "type": "object",
            "properties": {"primitives": {"type": "array", "items": {"$ref": ref}}}}


class RelativeRefs(unittest.TestCase):
    def run_check(self, ref, prim_name="MPEG_scene_interactivity.trigger.primitive.schema.json"):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "extensions" / "MPEG"
            (root / "MPEG_scene_interactivity" / "schema").mkdir(parents=True)
            (root / "MPEG_node_interactivity" / "schema").mkdir(parents=True)
            (root / "MPEG_scene_interactivity" / "schema" / prim_name).write_text(json.dumps(PRIM), encoding="utf-8")
            (Path(td) / "outside.schema.json").write_text(json.dumps(PRIM), encoding="utf-8")
            (root / "MPEG_node_interactivity" / "schema" / "MPEG_node_interactivity.trigger.schema.json").write_text(
                json.dumps(node_schema(ref)), encoding="utf-8")
            rep = mv.Report()
            mv.check_json_and_schema(root / "MPEG_node_interactivity", "MPEG_node_interactivity", {}, rep)
            return {r["check"]: r["status"] for r in rep.results}

    def test_relative_ref_resolves(self):
        st = self.run_check("../../MPEG_scene_interactivity/schema/MPEG_scene_interactivity.trigger.primitive.schema.json")
        self.assertEqual(st["schema-ref-resolution"], "PASS")
        self.assertEqual(st["schema-compiles"], "PASS")

    def test_relative_ref_case_mismatch_fails(self):
        st = self.run_check("../../MPEG_scene_interactivity/schema/MPEG_scene_interactivity.trigger.Primitive.schema.json")
        self.assertEqual(st["schema-ref-resolution"], "FAIL")

    def test_relative_ref_outside_prefix_tree_fails(self):
        st = self.run_check("../../../../outside.schema.json")
        self.assertEqual(st["schema-ref-resolution"], "FAIL")

    def test_exists_case_sensitive_detects_case_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "Figures").mkdir()
            (Path(td) / "Figures" / "a.png").write_bytes(b"x")
            self.assertTrue(mv.exists_case_sensitive(Path(td) / "Figures" / "a.png"))
            self.assertFalse(mv.exists_case_sensitive(Path(td) / "figures" / "a.png"))
            self.assertFalse(mv.exists_case_sensitive(Path(td) / "Figures" / "A.png"))


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True).stdout.decode().strip()


class SchemaCorrectionReplay(unittest.TestCase):
    """A JSON destination differing from its source PASSes only as source + documented schema transform."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.src = Path(self.td.name) / "src"
        self.dst = Path(self.td.name) / "dst"
        self.src.mkdir()
        self.dst.mkdir()
        git(self.src, "init", "-q")
        self.text = '{\n  "$ref": "textureInfo.schema.json"\n}\n'
        (self.src / "a.schema.json").write_text(self.text, encoding="utf-8")
        git(self.src, "add", "a.schema.json")
        git(self.src, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "s")
        self.commit = git(self.src, "rev-parse", "HEAD")
        self.manifest = [{"commit": self.commit, "source_path": "a.schema.json", "destination": "x/a.schema.json",
                          "source_sha256": hashlib.sha256(self.text.encode()).hexdigest()}]
        (self.dst / "x").mkdir()

    def tearDown(self):
        self.td.cleanup()

    def status(self, dest_text, transforms):
        (self.dst / "x" / "a.schema.json").write_text(dest_text, encoding="utf-8")
        rep = mv.Report()
        mv.check_equivalence(self.dst, self.manifest, {"transforms": transforms}, rep, source_repo=self.src)
        return [r for r in rep.results if r["check"] == "source-equivalence"][0]

    FIX = {"id": "C-ref", "category": "C", "schema": True, "type": "replace", "old": '"textureInfo.schema.json"',
           "new": '"material.textureInfo.schema.json"', "files": ["x/a.schema.json"], "expected_total": 1}

    def test_documented_correction_passes_with_review_flag(self):
        r = self.status('{"$ref": "material.textureInfo.schema.json"}', [self.FIX])
        self.assertEqual(r["status"], "PASS")
        self.assertIn("independent review required", r["message"])

    def test_undocumented_change_fails(self):
        r = self.status('{"$ref": "material.textureInfo.schema.json"}', [])
        self.assertEqual(r["status"], "FAIL")

    def test_change_beyond_documented_correction_fails(self):
        r = self.status('{"$ref": "material.textureInfo.schema.json", "minimum": 1}', [self.FIX])
        self.assertEqual(r["status"], "FAIL")

    def test_non_schema_transform_is_not_applied_to_json(self):
        fix = dict(self.FIX, schema=False)
        r = self.status('{"$ref": "material.textureInfo.schema.json"}', [fix])
        self.assertEqual(r["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
