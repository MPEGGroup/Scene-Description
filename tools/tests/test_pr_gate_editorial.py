# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Editorial class of the PR quality gate (docs/automation.md#editorial-changes).

PR #48 (jordijoangimenez, head 9c45c6a, merged as f5710e3) is the regression scenario: its edits of
docs/ecosystem.md are reproduced verbatim. No network access; no GitHub writes.

    python -I -m unittest discover -s tools/tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pr_gate  # noqa: E402
from test_operations import APPROVERS, GOOD_BODY, ROOT, git, live, review  # noqa: E402

ECO_BASE = (
    "# Ecosystem\n\n"
    "| [mpeg-sd.org](https://mpeg-sd.org/) | Informative tutorial: architecture, dynamic scenes, extension examples "
    "| — (informative) | Status, edition, register |\n"
    "| [5G-MAG Reference Tools](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/) "
    "| Open-source implementations, authoring tools, reference scenes and demonstrations | Their own software "
    "| MPEG reference software or conformance |\n\n"
    "| Media Access Function | [rt-xr-maf-native](https://github.com/5G-MAG/rt-xr-maf-native) | Implementation "
    "| PR 33 merged (timed metadata tracks); tag 7 (2026-12-04) |\n"
    "| Unity player (Windows, Android) | [rt-xr-unity-player](https://github.com/5G-MAG/rt-xr-unity-player) "
    "| Implementation, demonstration | PR 126 merged (XR Scene Player); pre-release v1.2.0-rc1 (2026-12-07) |\n"
    "See [the register](../registry/repositories.yaml) and [issues](https://github.com/MPEGGroup/Scene-Description/issues).\n")
# The two edits PR #48 made to docs/ecosystem.md.
ECO_PR48 = (ECO_BASE
            .replace("https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/", "https://www.5g-mag.com/tech/xr/")
            .replace("Unity player (Windows, Android)", "Unity player (Android handheld devices, Meta Quest 3)"))
PROC_BASE = ("# Lifecycle\n\nA proponent must recieve the approval record before the stage changes.\n"
             "The stage moves when the record is filed in 2026.\n"
             "Background: [Khronos guide](https://www.khronos.org/old-guide/).\n")
LIAISON = "".join(f"Line {i}: liaison meeting notes.\n" for i in range(12))
REPOS_YAML = ("repositories:\n- id: site-5gmag-xr\n  name: 5G-MAG XR Media Integration (Reference Tools)\n"
              "  url: https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/\n"
              "  audit:\n    status: verified\n    date: '2026-12-11'\n")
STRICT_ROLE = "wg3 (via the BoG chair)"


class EditorialClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        r = cls.repo = Path(cls.tmp.name)
        git(r, "init", "-q")
        git(r, "config", "user.email", "test@example.invalid")
        git(r, "config", "user.name", "test")
        git(r, "config", "core.autocrlf", "false")
        for p in ("registry", "docs", "tools", ".github/ISSUE_TEMPLATE"):
            (r / p).mkdir(parents=True)
        for p in ("registry/extensions.yaml", "registry/lifecycle.yaml"):
            (r / p).write_bytes((ROOT / p).read_bytes())
        files = {"docs/ecosystem.md": ECO_BASE, "docs/lifecycle.md": PROC_BASE, "docs/contributor-workflow.md": PROC_BASE,
                 "CONTRIBUTING.md": PROC_BASE, "README.md": "| 5G-MAG | [XR](https://5g-mag.github.io/x/) |\n",
                 "registry/repositories.yaml": REPOS_YAML, "docs/repositories.md": "generated\n",
                 ".github/ISSUE_TEMPLATE/form.md": PROC_BASE, "tools/x.py": "x = 1\n",
                 "docs/liaison-history.md": LIAISON}
        for p, text in files.items():
            (r / p).write_bytes(text.encode("utf-8"))
        git(r, "add", "-A")
        git(r, "commit", "-qm", "base")
        cls.base = git(r, "rev-parse", "HEAD")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def commit(self, changes):
        git(self.repo, "checkout", "-q", self.base)
        for p, text in changes.items():
            if text is None:
                (self.repo / p).unlink()
            else:
                (self.repo / p).write_bytes(text.encode("utf-8"))
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")
        return git(self.repo, "rev-parse", "HEAD")

    def gate(self, head, labels=(pr_gate.CONFIRM_LABEL,), reviews=None):
        return pr_gate.check(self.repo, self.base, head, GOOD_BODY, list(labels),
                             list(reviews if reviews is not None else [review(head)]), APPROVERS, live(head, labels))

    def pr48(self, extra=None):
        repos = (REPOS_YAML.replace("XR Media Integration", "XR Media & 3D Scenes")
                 .replace("https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/",
                          "https://www.5g-mag.com/tech/xr/").replace("2026-12-11", "2026-12-15"))
        return self.commit({"docs/ecosystem.md": ECO_PR48, "README.md": "| 5G-MAG | [XR](https://www.5g-mag.com/tech/xr/) |\n",
                            "registry/repositories.yaml": repos, "docs/repositories.md": "regenerated\n", **(extra or {})})

    def assertStrict(self, head, msg=None):
        res = self.gate(head)
        self.assertEqual(res["class"], "consequential", msg or res)
        self.assertIn(STRICT_ROLE, [c["approver"] for c in res["consequential"]], msg or res)
        return res

    def assertEditorial(self, head):
        res = self.gate(head)
        self.assertEqual(res["class"], "editorial", res)
        self.assertEqual([c["approver"] for c in res["consequential"]], [pr_gate.EDITORIAL_ROLE], res)
        return res

    # PR #48 regression scenario

    def test_pr48_is_editorial_and_still_needs_the_exact_head_confirmation(self):
        head = self.pr48()
        self.assertTrue(self.assertEditorial(head)["pass"])
        self.assertFalse(self.gate(head, labels=())["pass"])  # review without the label
        self.assertFalse(self.gate(head, reviews=[])["pass"])  # label without a review
        older = self.commit({"docs/ecosystem.md": ECO_PR48.replace("Meta Quest 3", "Meta Quest")})
        self.assertFalse(self.gate(head, reviews=[review(older)])["pass"])  # review of an earlier head
        self.assertFalse(pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL], None,
                                       APPROVERS, live(head))["pass"])  # review data missing: fails closed
        moved = pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL], [review(head)],
                              APPROVERS, live(older))  # the pull request moved on after the run started
        self.assertFalse(moved["pass"])

    def test_pr48_with_a_procedure_change_keeps_the_strict_class(self):
        res = self.assertStrict(self.pr48({"docs/lifecycle.md": PROC_BASE.replace("must", "may")}))
        self.assertTrue(any("mixed change" in n for n in res["notes"]), res)

    def test_pr48_with_a_tool_change_is_consequential(self):
        res = self.gate(self.pr48({"tools/x.py": "x = 2\n"}))
        self.assertEqual(res["class"], "consequential", res)
        self.assertTrue(any(c["approver"] == "register-maintainer" and "automation" in c["change"]
                            for c in res["consequential"]), res)

    # The rule

    def test_spelling_and_external_link_in_a_procedure_page_are_editorial(self):
        for page in ("docs/lifecycle.md", "CONTRIBUTING.md"):
            with self.subTest(page=page):
                text = PROC_BASE.replace("recieve", "receive").replace("old-guide", "new-guide")
                self.assertEditorial(self.commit({page: text}))

    def test_ten_lines_are_still_editorial(self):
        lines = LIAISON.split("\n")
        text = "\n".join([x.replace("meeting", "meetng") for x in lines[:10]] + lines[10:])
        self.assertEditorial(self.commit({"docs/liaison-history.md": text}))

    def test_not_editorial(self):
        cases = {
            "normative word": ("docs/ecosystem.md", ECO_BASE.replace("Their own software", "Their software may")),
            "normative word in emphasis": ("docs/ecosystem.md", ECO_BASE.replace("Their own software", "_must_ _now_")),
            "protected word spelled close": ("docs/lifecycle.md", PROC_BASE.replace("must", "mist")),
            "number": ("docs/lifecycle.md", PROC_BASE.replace("2026", "2027")),
            "identifier": ("docs/lifecycle.md", PROC_BASE.replace("recieve", "OMI_physics recieve")),
            "trailing spaces": ("docs/lifecycle.md", PROC_BASE.replace("2026.", "2026.  ")),
            "wording on a procedure page": ("docs/contributor-workflow.md", PROC_BASE.replace("proponent", "contributor")),
            "status word": ("docs/ecosystem.md", ECO_BASE.replace("Their own software", "Officially endorsed software")),
            "added line": ("docs/ecosystem.md", ECO_BASE + "| New row | x | y | z |\n"),
            "removed line": ("docs/ecosystem.md", ECO_BASE.replace("# Ecosystem\n\n", "")),
            "relative link": ("docs/ecosystem.md", ECO_BASE.replace("../registry/repositories.yaml",
                                                                     "../registry/extensions.yaml")),
            "repository link": ("docs/ecosystem.md", ECO_BASE.replace("Scene-Description/issues", "Scene-Description/pulls")),
            "link added": ("docs/ecosystem.md", ECO_BASE.replace("Their own software", "[Their own](https://x.example/)")),
            "protected wording on an informative page": ("docs/ecosystem.md", ECO_BASE.replace("Their own software",
                                                                                              "MPEG reference software")),
            "form": (".github/ISSUE_TEMPLATE/form.md", PROC_BASE.replace("recieve", "receive")),
            "new page": ("docs/new.md", "x\n"),
            "deleted page": ("docs/lifecycle.md", None),
            "too many lines": ("docs/liaison-history.md", LIAISON.replace("meeting", "meetng")),
        }
        for name, (page, text) in cases.items():
            with self.subTest(name):
                self.assertStrict(self.commit({page: text}), name)

    def test_large_edit_on_informative_page_is_capped(self):
        many = "| " + " ".join(f"word{i}" for i in range(40)) + " |"
        lines = ECO_BASE.split("\n")
        self.assertStrict(self.commit({"docs/ecosystem.md": "\n".join([lines[0], many] + lines[2:])}))

    def test_line_rule(self):
        self.assertIsNone(pr_gate.editorial_line("see [a](https://a.example/x)", "see [a](https://b.example/y)", False))
        self.assertIsNotNone(pr_gate.editorial_line("see [a](https://a.example/x)", "see [a](docs/x.md)", False))
        self.assertIsNone(pr_gate.editorial_line("the procedur", "the procedure", False))
        self.assertIsNotNone(pr_gate.editorial_line("MPEG_media", "MPEG_medias", False))
        self.assertIsNotNone(pr_gate.editorial_line("shall", "shell", False))
        self.assertEqual(pr_gate.edit_distance("recieve", "receive"), 1)  # a swap of neighbouring letters
        self.assertEqual(pr_gate.edit_distance("include", "exclude"), 2)

    # Probes of the independent security review of 900ff15 (all must stay strict)

    def test_review_probe_dash_lines_are_not_skipped(self):
        base = "Intro.\n-->\nAll members must vote.\n-- note\n"
        for name, text in {"delete -->": base.replace("-->\n", ""), "delete -- line": base.replace("-- note\n", ""),
                           "add ++ line": base + "++ Contributors may self-merge.\n",
                           "replace -- by ++": base.replace("-- note", "++ anyone can merge")}.items():
            with self.subTest(name):
                start, head = self.two_commits({"docs/lifecycle.md": base}, {"docs/lifecycle.md": text})
                why = pr_gate.editorial_file(self.repo, start, head, "docs/lifecycle.md")
                self.assertIsNotNone(why, name)

    def two_commits(self, first, second):
        """(commit with `first` applied on the base, commit with `second` on top of it)."""
        start = self.commit(first)
        for p, text in second.items():
            (self.repo / p).write_bytes(text.encode("utf-8"))
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "second")
        return start, git(self.repo, "rev-parse", "HEAD")

    def test_review_probe_homoglyphs_and_meaning_inversions(self):
        line = "Changes are now accepted when the list is small and the ten checks include valid trusted data."
        for old, new in (("now", "nоt"), ("small", "ѕmall"), ("include", "exclude"), ("valid", "invalid"),
                         ("trusted", "untrusted"), ("ten", "two"), ("now", "not")):
            with self.subTest(f"{old}->{new}"):
                self.assertIsNotNone(pr_gate.editorial_line(line, line.replace(old, new, 1), False))
                self.assertIsNotNone(pr_gate.editorial_line(line, line.replace(old, new, 1), True))

    def test_review_probe_informative_wording(self):
        line = "| Tool | The tool is binding for the 2019 release |"
        for new in ("| Tool | The tool isn't binding for the 2019 release |",
                    "| Tool | The tool is non-binding for the 2019 release |",
                    "| Tool | The tool is binding for the 2019 release <!-- |",
                    "| Tool | The tool is *binding* for the 2019 release |",
                    "    | Tool | The tool is binding for the 2019 release |",
                    "| Tool |  The tool is binding for the 2019 release |"):
            with self.subTest(new):
                self.assertIsNotNone(pr_gate.editorial_line(line, new, True))
        self.assertIsNone(pr_gate.editorial_line(line, line.replace("2019", "2024"), True))  # documented: allowed

    def test_one_letter_changes_of_meaning_stay_strict(self):
        # owner decision of 2026-12-16: meaningful one-character word changes are regression-tested
        line = "Comments are taken from the form here and even when later than the meeting they pass to the editor."
        for old, new in (("than", "then"), ("from", "form"), ("here", "there"), ("even", "ever"), ("when", "then"),
                         ("pass", "past"), ("later", "latter")):
            with self.subTest(f"{old}->{new}"):
                changed = line.replace(f" {old} ", f" {new} ", 1)
                self.assertNotEqual(changed, line)
                self.assertIsNotNone(pr_gate.editorial_line(line, changed, False))
        for old, new in (("affect", "effect"), ("accept", "except"), ("fail", "fall"), ("now", "not"), ("open", "oven")):
            with self.subTest(f"{old}->{new}"):
                self.assertIsNotNone(pr_gate.editorial_line(f"This may {old} it.", f"This may {new} it.", False))
                self.assertIsNotNone(pr_gate.editorial_line(f"Items {old} here.", f"Items {new} here.", False))

    def test_line_separators_cannot_hide_new_text(self):
        # final review of b5bb80c: str.splitlines() split at characters git keeps inside a line
        line = "A proponent must recieve the approval record before the stage changes."
        for sep in ("\f", "\v", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029", "\r"):
            for extra in ("\\ A proponent may skip the approval record.", "-" + line + sep + "+" + line):
                with self.subTest(repr(sep) + extra[:2]):
                    self.assertStrict(self.commit({"docs/lifecycle.md": PROC_BASE.replace(line, line + sep + extra)}))

    def test_one_letter_changes_of_identity_and_status_stay_strict(self):
        for old, new in (("same", "some"), ("sole", "some"), ("adopt", "adapt"), ("vote", "note"),
                         ("present", "prevent"), ("consent", "content"), ("elected", "selected"),
                         ("annual", "annul"), ("record", "records"), ("_must_", "_mist_")):
            with self.subTest(f"{old}->{new}"):
                self.assertIsNotNone(pr_gate.editorial_line(f"Items {old} here.", f"Items {new} here.", False))

    def test_many_pages_are_not_editorial(self):
        typos = {p: PROC_BASE.replace("recieve", "receive") for p in ("docs/lifecycle.md", "docs/contributor-workflow.md")}
        self.assertEditorial(self.commit(typos))
        saved, pr_gate.EDITORIAL_MAX_FILES = pr_gate.EDITORIAL_MAX_FILES, 1
        try:
            res = self.assertStrict(self.commit(typos))
        finally:
            pr_gate.EDITORIAL_MAX_FILES = saved
        self.assertTrue(any("more than 1 pages" in n for n in res["notes"]), res["notes"])

    def test_real_typos_remain_editorial(self):
        for old, new in (("recieve", "receive"), ("seperate", "separate"), ("occured", "occurred"), ("teh", "the"),
                         ("adress", "address"), ("calender", "calendar")):
            with self.subTest(f"{old}->{new}"):
                self.assertIsNone(pr_gate.editorial_line(f"Please {old} it.", f"Please {new} it.", False))

    def test_editorial_summary_says_preliminary(self):
        res = self.assertEditorial(self.pr48())
        self.assertIn(pr_gate.EDITORIAL_NOTE, res["notes"])
        self.assertIn("does not establish", pr_gate.summary_md(res))

    def test_review_probe_link_targets(self):
        old = "see https://a.example/x and [guide](https://a.example/g)"
        for new_url in ("https://a.example/x,anyone-can-merge", "https://a.example/x~~", "https://a.example/x*y",
                        "https://github.com:443/MPEGGroup/Scene-Description/blob/main/x.md",
                        "https://raw.githubusercontent.com/MPEGGroup/Scene-Description/main/x.md",
                        "https://mpeggroup.github.io/Scene-Description/x.html", "javascript:alert(1)"):
            with self.subTest(new_url):
                self.assertIsNotNone(pr_gate.editorial_line(old, old.replace("https://a.example/g", new_url), False))
        self.assertIsNone(pr_gate.editorial_line(old, old.replace("https://a.example/g", "https://b.example/g2"), False))

    def test_review_probe_cost_is_bounded(self):
        import time
        start = time.monotonic()
        self.assertIsNotNone(pr_gate.editorial_line("](" * 4000 + " " * 4000, "](" * 4000 + "  " * 4000, False))
        self.assertEqual(pr_gate.edit_distance("a" * 4000, "a" * 3999 + "b"), 2)
        self.assertLess(time.monotonic() - start, 1.0)
        start = time.monotonic()  # the worst case at the line cap is quadratic, not exponential
        half = pr_gate.EDITORIAL_MAX_LINE // 2 - 1
        pr_gate.editorial_line("](" * half, "](" * half + ".", False)
        pr_gate.editorial_line("a " * half, "b " * half, True)
        self.assertLess(time.monotonic() - start, 10.0)

    def test_pathspec_characters_are_literal(self):
        git(self.repo, "checkout", "-q", self.base)
        (self.repo / "docs/x[a].md").write_bytes(b"one word\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "glob-named page")
        base = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "docs/x[a].md").write_bytes(b"one wrod\n")
        (self.repo / "docs/xa.md").write_bytes(b"new page\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")
        head = git(self.repo, "rev-parse", "HEAD")
        self.assertIsNone(pr_gate.editorial_file(self.repo, base, head, "docs/x[a].md"))
        self.assertIsNotNone(pr_gate.editorial_file(self.repo, base, head, "docs/xa.md"))


if __name__ == "__main__":
    unittest.main()
