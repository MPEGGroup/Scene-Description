# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Extension owner view (tools/contributors.py)."""
import copy
import re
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


class SiteLayout(unittest.TestCase):
    """docs/contributors.md has the same lists and code blocks on GitHub and on the site (Python-Markdown)."""

    @classmethod
    def setUpClass(cls):
        cls.page = contributors.render(DATA, "2026-01-01")
        cls.n = len(DATA["packages"])

    def test_nested_blocks_are_indented_by_four_or_eight_spaces(self):
        fence = False
        for ln in self.page.splitlines():
            if ln.lstrip().startswith("```"):
                fence = not fence
                self.assertFalse(ln.startswith(" "), "a fenced block in a list item is not code on the site")
            if fence or not ln.startswith(" ") or not ln.strip():
                continue
            self.assertRegex(ln, r"^(    \S|        \S)", repr(ln[:40]))

    def test_placeholder_in_text_is_not_an_html_tag(self):
        prose = re.sub(r"`[^`]*`", "", re.sub(r"(?m)^ {8}.*$", "", self.page))
        prose = re.sub(r"<!--.*?-->|<a id=\"[\w-]+\"></a>", "", prose, flags=re.S)
        self.assertNotRegex(prose, r"<[A-Za-z]")
        self.assertIn("ext:&lt;identifier>", self.page)

    def test_only_complete_code_spans_keep_the_less_than_sign(self):
        for source, expected in (("a <b> `c <d>` <e>", "a &lt;b> `c <d>` &lt;e>"),
                                 ("``c <d>`` <e>", "``c <d>`` &lt;e>"),
                                 ("``c ` <d>`` <e>", "``c ` <d>`` &lt;e>"),
                                 ("a ` <b> c", "a ` &lt;b> c"),
                                 ("`` <b> ` <c>", "`` &lt;b> ` &lt;c>"),
                                 (r"\`<b>\`", r"\`&lt;b>\`"),
                                 (r"\``c <d>` <e>", r"\``c <d>` &lt;e>"),
                                 (r"ext:\<b>", "ext:&lt;b>")):
            with self.subTest(source=source):
                self.assertEqual(contributors.text(source), expected)

    def test_site_renderer_keeps_lists_and_code_blocks(self):
        try:
            import markdown
        except ImportError:
            self.skipTest("preview dependency (tools/requirements-preview.txt) not installed")
        html = markdown.markdown(self.page, extensions=["tables", "fenced_code", "toc", "sane_lists"])
        self.assertEqual(html.count("<pre><code>"), self.n)  # one test command per group, as a code block
        self.assertEqual(html.count("<li><strong>What do I need to change?</strong><ol>"),
                         sum(1 for p in DATA["packages"] if p["to_change"]))
        for q in ("How do I request review?", "What blocks submission?", "Next action:"):  # items, not paragraph text
            self.assertEqual(len(re.findall(r"<li>\s*(?:<p>)?<strong>" + re.escape(q), html)), self.n, q)
        self.assertNotRegex(re.sub(r"<pre>.*?</pre>", "", html, flags=re.S), r"(?m)^\s*(- |\d+\. )")
        self.assertNotIn("<identifier>", html)


if __name__ == "__main__":
    unittest.main()
