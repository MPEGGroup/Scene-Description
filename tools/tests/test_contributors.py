# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Extension owner view (tools/contributors.py)."""
import copy
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import contributors  # noqa: E402

DATA = contributors.load(ROOT / "registry/contributors.yaml")
REG = contributors.load(ROOT / "registry/extensions.yaml")


class ContributorView(unittest.TestCase):
    def test_register_data_is_valid(self):
        self.assertEqual(contributors.validate(DATA, REG, ROOT), [])

    def test_page_answers_the_six_questions_per_group(self):
        page = contributors.render(DATA, "2026-01-01")
        for q in ("What am I responsible for?", "What has already been prepared?", "What do I need to change?",
                  "How do I test my changes?", "How do I request review?", "Who submits the package to Khronos?"):
            self.assertEqual(page.count(f"**{q}**"), len(DATA["packages"]), q)
        self.assertIn("## Validator contribution", page)
        self.assertIn("not ISO/IEC 23090-24 reference software or conformance evidence", page)

    def test_unknown_identifier_and_entry_mismatch_are_errors(self):
        d = copy.deepcopy(DATA)
        d["packages"][0]["extensions"] = ["MPEG_not_registered"]
        errs = contributors.validate(d, REG, ROOT)
        self.assertTrue(any("not in the public register" in e for e in errs), errs)
        self.assertTrue(any("which the package does not list" in e for e in errs), errs)

    def test_email_address_is_refused(self):
        d = copy.deepcopy(DATA)
        d["packages"][0]["next_action"] = "Contact jane.doe@example.org"
        self.assertTrue(any("e-mail" in e for e in contributors.validate(d, REG, ROOT)))

    def test_schema_rejects_unknown_blocker_kind(self):
        d = copy.deepcopy(DATA)
        d["packages"][0]["blockers"] = [{"kind": "other", "text": "x"}]
        self.assertTrue(contributors.validate(d, REG, ROOT))

    def test_check_reports_stale_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ("registry/contributors.yaml", "registry/extensions.yaml",
                        "registry/schema/contributors.schema.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, root / rel)
            (root / "docs").mkdir()
            self.assertEqual(contributors.main(["--root", str(root), "--check"]), 1)
            self.assertEqual(contributors.main(["--root", str(root)]), 0)
            self.assertEqual(contributors.main(["--root", str(root), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
