# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Site presentation (theme/, theme/README.md): shared components, logo provenance, preserved anchors."""
import hashlib
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import preview  # noqa: E402

try:
    import markdown  # noqa: F401  (preview dependency; not installed in CI)
    HAVE_MARKDOWN = True
except ImportError:
    HAVE_MARKDOWN = False

ROOT = preview.ROOT
COMMIT = "0123456789abcdef0123456789abcdef01234567"


class StatusDecoration(unittest.TestCase):
    TABLE = ("<h2>Evidence</h2><table>\n<thead>\n<tr>\n<th>Kind</th>\n<th>Status</th>\n</tr>\n</thead>\n<tbody>\n"
             "<tr>\n<td>verified</td>\n<td>verified</td>\n</tr>\n<tr>\n<td>a</td>\n<td>claimed, not verified</td>\n</tr>\n"
             "<tr>\n<td>b</td>\n<td>verified by someone</td>\n</tr>\n<tr>\n<td>c</td>\n<td><a href=\"x\">not found</a></td>\n</tr>\n"
             "</tbody>\n</table>")

    def test_only_exact_values_in_status_columns_are_marked_and_text_is_kept(self):
        out = preview.decorate_tables(self.TABLE)
        self.assertIn('<td><span class="pill pill-ok">verified</span></td>', out)
        self.assertIn('<td>verified</td>', out, "a non-status column is never decorated")
        self.assertIn('<span class="pill pill-pending">claimed, not verified</span>', out)
        self.assertIn("<td>verified by someone</td>", out, "values outside the vocabulary are left as they are")
        self.assertIn('<td><a href="x">not found</a></td>', out, "cells with markup are left as they are")
        self.assertEqual(re.sub(r"<[^>]+>", "", out), re.sub(r"<[^>]+>", "", self.TABLE), "visible text unchanged")

    def test_tables_get_a_named_scroll_region(self):
        out = preview.decorate_tables(self.TABLE)
        self.assertIn('<div class="table-scroll" role="region" tabindex="0" aria-label="Evidence (table)"><table>', out)


class LogoProvenance(unittest.TestCase):
    def test_logo_files_match_the_recorded_hashes_and_are_annotated(self):
        record = (ROOT / "theme/README.md").read_text(encoding="utf-8")
        for name in ("mpeg-logo.png", "mpeg-logo-inverted.png"):
            digest = hashlib.sha256((ROOT / "theme" / name).read_bytes()).hexdigest()
            self.assertIn(f"`{name}` {digest}", record, f"{name}: SHA-256 differs from theme/README.md")
        reuse = (ROOT / "REUSE.toml").read_text(encoding="utf-8")
        self.assertIn('"theme/mpeg-logo.png"', reuse)
        self.assertIn('SPDX-License-Identifier = "LicenseRef-MPEG-Logo"', reuse)
        self.assertTrue((ROOT / "LICENSES/LicenseRef-MPEG-Logo.txt").is_file())


class NarrowScreens(unittest.TestCase):
    def test_long_names_in_the_main_content_break_instead_of_widening_the_page(self):
        css = re.sub(r"/\*.*?\*/", "", (ROOT / "theme/site.css").read_text(encoding="utf-8"), flags=re.S)
        rules = re.findall(r"(?:^|\})\s*main\s*\{([^}]*)\}", css)
        self.assertTrue(rules, "theme/site.css has a rule for main")
        self.assertRegex(" ".join(rules), r"overflow-wrap:\s*break-word\s*;",
                         "break-word keeps the minimum width of table columns; 'anywhere' would not")


@unittest.skipUnless(HAVE_MARKDOWN, "preview dependency (tools/requirements-preview.txt) not installed")
class ReferenceAtLineStart(unittest.TestCase):
    """A list item or line that starts with an issue or pull request reference is text, as on GitHub, not a heading."""

    def render(self, text):
        return preview.renderer().convert(text)

    def assertNoHeading(self, out):
        self.assertNotRegex(out, r"<h[1-6]\b", out)

    def test_list_items_starting_with_a_reference_keep_their_text(self):
        out = self.render("- Package to be aligned\n- #2573 also edits the legacy extension index (not carried over)\n")
        self.assertNoHeading(out)
        self.assertIn("<li>#2573 also edits the legacy extension index (not carried over)</li>", out)

    def test_several_references_ordered_lists_and_nested_items(self):
        out = self.render("1. #2501 closed duplicate; #2276 (2023 draft) open and superseded\n"
                          "2. #33 tracking issue\n    - #2280 (2023 draft) open and superseded\n")
        self.assertNoHeading(out)
        for item in ("#2501 closed duplicate; #2276 (2023 draft) open and superseded", "#33 tracking issue",
                     "#2280 (2023 draft) open and superseded"):
            self.assertIn(item, out)

    def test_links_after_a_leading_reference_are_kept(self):
        out = self.render("- #2573 see [KhronosGroup/glTF#2573](https://github.com/KhronosGroup/glTF/pull/2573)\n")
        self.assertNoHeading(out)
        self.assertIn('<li>#2573 see <a href="https://github.com/KhronosGroup/glTF/pull/2573">KhronosGroup/glTF#2573'
                      '</a></li>', out)

    def test_reference_at_the_start_of_a_paragraph_or_continuation_line(self):
        for text in ("#12 opened by the coordinator\n", "Depends on\n#2490 (merged)\n"):
            with self.subTest(text=text):
                out = self.render(text)
                self.assertNoHeading(out)
                self.assertIn("#" + text.split("#", 1)[1].split(" ", 1)[0], out)

    def test_headings_with_a_space_still_render_with_their_anchors(self):
        out = self.render("# Title\n\nText\n## 2. Known gaps ##\n\n###\tTabbed\n\n- item\n")
        self.assertIn('<h1 id="title">Title</h1>', out)
        self.assertIn('<h2 id="2-known-gaps">2. Known gaps</h2>', out)
        self.assertIn('<h3 id="tabbed">Tabbed</h3>', out)

    def test_a_reference_or_heading_line_in_a_fenced_code_block_stays_code(self):
        out = self.render("Text\n\n```\n#2573 also edits the legacy extension index\n# comment\n```\n")
        self.assertNoHeading(out)
        self.assertIn("<pre><code>#2573 also edits the legacy extension index\n# comment\n</code></pre>", out)

    def test_in_page_anchor_links_and_anchor_style_paragraphs_are_untouched(self):
        out = self.render("See [the gaps](#known-gaps-and-issues).\n\n#known-gaps-and-issues is the anchor\n\n"
                          "## Known gaps and issues\n")
        self.assertIn('<a href="#known-gaps-and-issues">the gaps</a>', out)
        self.assertIn("<p>#known-gaps-and-issues is the anchor</p>", out)
        self.assertIn('<h2 id="known-gaps-and-issues">Known gaps and issues</h2>', out)
        self.assertEqual(len(re.findall(r"<h[1-6]\b", out)), 1, out)


@unittest.skipUnless(HAVE_MARKDOWN, "preview dependency (tools/requirements-preview.txt) not installed")
class ThemedSiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "site"
        assert preview.main(["--out", str(cls.out), "--publish", "--commit", COMMIT, "--check"]) == 0

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def pages(self):
        return [p for p in self.out.rglob("*.html")]

    def test_every_page_shares_header_navigation_notice_footer_and_stylesheet(self):
        for p in self.pages():
            page = p.read_text(encoding="utf-8")
            rel = p.relative_to(self.out).as_posix()
            up = "../" * rel.count("/")
            with self.subTest(page=rel):
                self.assertIn(f'<link rel="stylesheet" href="{up}assets/site.css">', page)
                self.assertIn('<a class="skip" href="#main">', page)
                self.assertIn('<nav class="top" aria-label="Main">', page)
                self.assertIn('<main id="main">' if rel != "site/index.html" else "<main>", page)
                self.assertIn('<footer class="site-footer">', page)
                self.assertIn(f'src="{up}assets/mpeg-logo.png"', page)
                self.assertIn(f'src="{up}assets/mpeg-logo-inverted.png"', page)
                self.assertRegex(page, r"(Public entry point for ISO/IEC 23090-14 and 23090-24)")
                self.assertLessEqual(page.count('aria-current="page"'), 2)  # navigation entry and breadcrumb
                self.assertIn('<div class="wrap" id="site-nav-links">', page)  # target of the mobile menu button
                self.assertEqual(page.count(" data-quick"), 2)  # Issues & feedback and Extensions stay visible
                self.assertIn('<details class="notice"><summary><strong>Public entry point</strong>', page)
                self.assertIn('src="' + up + 'assets/preview.js"', page)
                for part in ("proposals to WG 3 and are not yet adopted", "ISO/IEC text remain authoritative",
                             "WG 3 procedures: <strong>proposed</strong>", "the ISO/IEC text is authoritative"):
                    self.assertIn(part, page)  # summary distinctions and the complete notice text

    def test_logo_assets_are_byte_identical_and_no_external_resources_are_loaded(self):
        for name in ("mpeg-logo.png", "mpeg-logo-inverted.png"):
            self.assertEqual((self.out / "assets" / name).read_bytes(), (ROOT / "theme" / name).read_bytes())
        for p in self.pages():
            page = p.read_text(encoding="utf-8")
            loads = re.findall(r'<(?:script|img|link)\b[^>]*\b(?:src|href)="([^"]+)"', page)
            self.assertFalse([u for u in loads if re.match(r"^(?:[a-z]+:)?//", u)], p)

    def test_internal_links_of_the_shared_components_resolve(self):
        for p in (self.out / "index.html", self.out / "docs/extensions/MPEG_media.html", self.out / "site/index.html"):
            for href in re.findall(r'href="([^"#:]+)(?:#[^"]*)?"', p.read_text(encoding="utf-8")):
                self.assertTrue((p.parent / href).resolve().is_file(), f"{p.name}: {href}")

    def test_no_page_renders_a_list_item_as_a_heading(self):
        for p in self.pages():
            with self.subTest(page=p.relative_to(self.out).as_posix()):
                self.assertNotRegex(p.read_text(encoding="utf-8"), r"<li>\s*<h[1-6]\b")
        page = (self.out / "docs/extensions/MPEG_gaussian_splatting_transport.html").read_text(encoding="utf-8")
        self.assertIn("<li>#2573 also edits the legacy extension index (not carried over)</li>", page)

    def test_landing_portal_keeps_the_complete_readme_and_its_anchors(self):
        md = preview.renderer()
        readme_ids = set(re.findall(r'id="([^"]+)"', md.convert((ROOT / "README.md").read_text(encoding="utf-8"))))
        page = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertLessEqual(readme_ids, set(re.findall(r'id="([^"]+)"', page)))
        self.assertEqual(page.count("<h1"), 1)
        self.assertIn("Start here", page)
        for card in ("Extension catalogue", "Issues and feedback", "How to contribute", "Khronos migration",
                     "Implementation and conformance", "Validator", "GitHub Project", "Status dashboard"):
            self.assertIn(f">{card}</a></h3>", page)

    def test_dashboard_keeps_its_generated_content_and_strict_csp(self):
        page = (self.out / "site/index.html").read_text(encoding="utf-8")
        self.assertIn("default-src 'none'; script-src 'self'; style-src 'self'", page)
        self.assertIn('<body class="dashboard">', page)
        self.assertIn('<a href="../site/index.html" aria-current="page" class="here">Dashboard</a>', page)
        self.assertNotIn("style=", page)
        generated = (ROOT / "site/index.html").read_text(encoding="utf-8")
        for part in re.findall(r"<main>.*?</main>", generated, flags=re.S):
            self.assertIn(part, page, "the generated dashboard body is unchanged")


if __name__ == "__main__":
    unittest.main()
