# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
# REUSE-IgnoreStart  (test data quotes SPDX lines of target files)
"""Tests for tools/reuse_local.py: extension-local REUSE.toml files in a glTF-Community layout.

    python -I -m unittest discover -s tools/tests -v
"""
import sys
import tempfile
try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import reuse_local as rl  # noqa: E402

ROOT_UPSTREAM = ('version = 1\n\n[[annotations]]\npath = "**"\nprecedence = "closest"\n'
                 'SPDX-FileCopyrightText = "2026 The Khronos Group Inc."\nSPDX-License-Identifier = "CC-BY-4.0"\n')
README = "<!--\nSPDX-FileCopyrightText: 2022 ISO/IEC\nSPDX-License-Identifier: LicenseRef-ISO-IEC-23090-14\n-->\n\n# {n}\n"


def make_repo(tmp, names=("MPEG_a", "MPEG_b"), root=ROOT_UPSTREAM):
    repo = Path(tmp)
    (repo / "REUSE.toml").write_text(root, encoding="utf-8")
    for n in names:
        d = repo / "extensions" / "MPEG" / n
        (d / "schema").mkdir(parents=True)
        (d / "README.md").write_text(README.format(n=n), encoding="utf-8")
        (d / "schema" / f"{n}.schema.json").write_text("{}\n", encoding="utf-8")
    return repo


class ReuseLocal(unittest.TestCase):
    def test_write_then_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp)
            self.assertEqual(len(rl.check(repo, "MPEG")), 2)  # both folders lack REUSE.toml
            written, problems = rl.write(repo, "MPEG")
            self.assertEqual((written, problems), (["MPEG_a", "MPEG_b"], []))
            self.assertEqual(rl.check(repo, "MPEG"), [])

    def test_values_come_from_readme_and_path_is_relative(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, names=("MPEG_a",))
            rl.write(repo, "MPEG")
            raw = (repo / "extensions/MPEG/MPEG_a/REUSE.toml").read_bytes()
            self.assertNotIn(b"\r\n", raw)
            if tomllib is None:
                self.skipTest("tomllib needs Python 3.11 or later")
            doc = tomllib.loads(raw.decode("utf-8"))
            ann = doc["annotations"][0]
            self.assertEqual(doc["version"], 1)
            self.assertEqual(ann["path"], "**")
            self.assertEqual(ann["precedence"], "closest")
            self.assertEqual(ann["SPDX-FileCopyrightText"], "2022 ISO/IEC")
            self.assertEqual(ann["SPDX-License-Identifier"], "LicenseRef-ISO-IEC-23090-14")

    def test_modified_or_missing_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp)
            rl.write(repo, "MPEG")
            (repo / "extensions/MPEG/MPEG_a/REUSE.toml").write_text("version = 1\n", encoding="utf-8")
            (repo / "extensions/MPEG/MPEG_b/REUSE.toml").unlink()
            probs = rl.check(repo, "MPEG")
            self.assertTrue(any("MPEG_a" in p and "differs" in p for p in probs))
            self.assertTrue(any("MPEG_b" in p and "missing" in p for p in probs))

    def test_root_entries_reaching_vendor_folders_are_reported(self):
        for path in ('"extensions/MPEG/MPEG_a/**"', '"extensions/**"', "'extensions/*/x/**'", '"extensions/{a,b}/**"'):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as tmp:
                repo = make_repo(tmp, root=ROOT_UPSTREAM + f"\n[[annotations]]\npath = {path}\n")
                rl.write(repo, "MPEG")
                self.assertTrue(any("vendor path" in p for p in rl.check(repo, "MPEG")))

    def test_root_comment_and_unrelated_paths_are_not_reported(self):
        root = ROOT_UPSTREAM + '# extensions/MPEG/ is covered per folder\n[[annotations]]\npath = "vendors/*.txt"\n'
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, root=root)
            rl.write(repo, "MPEG")
            self.assertEqual(rl.check(repo, "MPEG"), [])

    def test_readme_without_header_needs_explicit_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = make_repo(tmp, names=("MPEG_a",))
            (repo / "extensions/MPEG/MPEG_a/README.md").write_text("# MPEG_a\n", encoding="utf-8")
            self.assertTrue(rl.write(repo, "MPEG")[1])
            written, problems = rl.write(repo, "MPEG", copyright_text="2025 ISO/IEC", license_id="LicenseRef-X")
            self.assertEqual((written, problems), (["MPEG_a"], []))
            self.assertEqual(rl.check(repo, "MPEG", copyright_text="2025 ISO/IEC", license_id="LicenseRef-X"), [])


if __name__ == "__main__":
    unittest.main()
# REUSE-IgnoreEnd
