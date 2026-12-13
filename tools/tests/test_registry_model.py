# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Tests for the registry model (one entry per normative identifier) and the strict folder mapping.

    python -I -m unittest discover -s tools/tests -v
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import registry_report as rr  # noqa: E402
import mpeg_ext_validate as mv  # noqa: E402

# Identifiers eligible for publication: ISO/IEC 23090-14:2025 Table 2 (19) + two Amd 1 identifiers disclosed in
# public pull requests (KhronosGroup/glTF#2573, #2554). Restricted identifiers are tested in test_publication.py
# with a synthetic restricted record.
NORMATIVE = {
    "MPEG_media", "MPEG_accessor_timed", "MPEG_buffer_circular", "MPEG_scene_dynamic", "MPEG_texture_video",
    "MPEG_mesh_linking", "MPEG_audio_spatial", "MPEG_viewport_recommended", "MPEG_animation_timing", "MPEG_anchor",
    "MPEG_scene_interactivity", "MPEG_node_interactivity", "MPEG_node_avatar", "MPEG_lights_texture_based",
    "MPEG_lights_punctual", "MPEG_primitive_V3C", "MPEG_sampler_YCbCr", "MPEG_haptic", "MPEG_haptic_material",
    "MPEG_gaussian_splatting_transport", "MPEG_material_stereo", "MPEG_node_mapping",
}


class RealRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = rr.load(TOOLS.parent / "registry/extensions.yaml")

    def test_valid(self):
        self.assertEqual(rr.validate(self.doc), [])

    def test_one_extension_entry_per_normative_identifier(self):
        ext = rr.extension_entries(self.doc)
        self.assertEqual(set(ext), NORMATIVE)
        self.assertTrue(all(len(v) == 1 for v in ext.values()))

    def test_grouped_labels_are_not_identifiers(self):
        for label in ("MPEG_interactivity", "MPEG_lighting", "MPEG_GS", "MPEG_sampler_ycbcr", "MPEG_Material_stereo"):
            self.assertNotIn(label, rr.extension_entries(self.doc))

    def test_shared_legacy_pr_kept(self):
        prs = {e["identifier"]: e["submission_package"]["legacy_prs"] for e in self.doc["extensions"] if e["entry_kind"] == "extension"}
        self.assertEqual(prs["MPEG_scene_interactivity"], prs["MPEG_node_interactivity"])
        self.assertEqual(prs["MPEG_lights_punctual"], prs["MPEG_lights_texture_based"])

    def test_map_folder(self):
        e, why = rr.map_folder(self.doc, "MPEG_media")
        self.assertEqual((e["identifier"], why), ("MPEG_media", None))
        for folder, expect in (("MPEG_lighting", "feature-group"), ("MPEG_interactivity", "feature-group"),
                               ("MPEG_GS", "historical alias"), ("MPEG_haptics", "historical alias"),
                               ("MPEG_sampler_ycbcr", "historical alias"), ("mpeg_media", "differs in case"),
                               ("MPEG_unknown", "not a registered")):
            e, why = rr.map_folder(self.doc, folder)
            self.assertIsNone(e, folder)
            self.assertIn(expect, why, folder)


class ModelViolations(unittest.TestCase):
    def setUp(self):
        self.doc = copy.deepcopy(rr.load(TOOLS.parent / "registry/extensions.yaml"))

    def ext(self, ident):
        return next(e for e in self.doc["extensions"] if e["identifier"] == ident and e["entry_kind"] == "extension")

    def test_duplicate_extension_entry(self):
        dup = copy.deepcopy(self.ext("MPEG_media"))
        dup["id"] = 999
        self.doc["extensions"].append(dup)
        self.assertTrue(any("2 extension entries" in x for x in rr.check_model(self.doc)))

    def test_update_without_extension(self):
        upd = copy.deepcopy(next(e for e in self.doc["extensions"] if e["entry_kind"] == "update"))
        upd.update(id=998, identifier="MPEG_not_registered")
        self.doc["extensions"].append(upd)
        self.assertTrue(any("has no extension entry" in x for x in rr.check_model(self.doc)))

    def test_alias_equal_to_identifier(self):
        self.ext("MPEG_anchor")["aliases"] = ["MPEG_media"]
        self.assertTrue(any("is a normative identifier" in x for x in rr.check_model(self.doc)))

    def test_feature_group_equal_to_identifier(self):
        self.ext("MPEG_anchor")["feature_group"] = "MPEG_media"
        self.assertTrue(any("feature_group" in x for x in rr.check_model(self.doc)))

    def test_path_must_be_identifier_folder(self):
        self.ext("MPEG_lights_punctual")["community"]["path"] = "extensions/MPEG/MPEG_lighting"
        self.assertTrue(any("must be extensions/MPEG/MPEG_lights_punctual" in x for x in rr.check_model(self.doc)))

    def test_retired_id_reuse(self):
        self.ext("MPEG_anchor")["id"] = self.doc["retired_ids"][0]["id"]
        self.assertTrue(any("retired" in x for x in rr.check_model(self.doc)))

    def test_case_variant(self):
        upd = copy.deepcopy(self.ext("MPEG_media"))
        upd.update(id=997, identifier="MPEG_Media", name="MPEG_Media", aliases=[])
        upd["community"]["path"] = "extensions/MPEG/MPEG_Media"
        self.doc["extensions"].append(upd)
        self.assertTrue(any("differ only in case" in x for x in rr.check_model(self.doc)))


class ValidatorDependencies(unittest.TestCase):
    def run_check(self, readme, schema_names=()):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "MPEG_anchor"
            (d / "schema").mkdir(parents=True)
            (d / "README.md").write_text(readme, encoding="utf-8")
            for s in schema_names:
                (d / "schema" / s).write_text("{}", encoding="utf-8")
            rep = mv.Report()
            mv.check_dependencies("MPEG_anchor", d, {"MPEG_anchor", "MPEG_media", "MPEG_haptic"}, rep,
                                  {"MPEG_haptics": "MPEG_haptic"})
            return rep.results[-1]

    def status(self, r):
        return r["status"] if isinstance(r, dict) else r[3]

    def test_identifier_ok(self):
        self.assertEqual(self.status(self.run_check("uses MPEG_media")), "PASS")

    def test_alias_rejected(self):
        self.assertEqual(self.status(self.run_check("uses MPEG_haptics")), "FAIL")

    def test_schema_object_stem_exact_case_only(self):
        names = ["MPEG_recommendedspatialcomputingconfig.schema.json"]
        self.assertEqual(self.status(self.run_check("see MPEG_recommendedspatialcomputingconfig", names)), "PASS")
        self.assertEqual(self.status(self.run_check("see MPEG_recommendedSpatialComputingConfig", names)), "FAIL")


if __name__ == "__main__":
    unittest.main()
