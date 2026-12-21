# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Tests for tools/environment.py: evidence rules, deliverable summary, generated views."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import environment as env  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REG = env.load(ROOT / "registry/extensions.yaml")
IMPS = env.load(ROOT / "registry/implementations.yaml")
REPOS = env.load(ROOT / "registry/repositories.yaml")
SCHEMAS = ROOT / "registry/schema"


def ev(**kw):
    base = dict(category="external-implementation", provider="5g-mag", status="verified", name="x", version="v1",
                edition="ISO/IEC 23090-14:2025", url="https://example.org/x", source="code", verified="2026-12-11")
    base.update(kw)
    return base


class Validation(unittest.TestCase):
    def errors(self, imps=None, repos=None, reg=None):
        return env.validate(reg or REG, imps or IMPS, repos or REPOS, SCHEMAS)

    def test_repository_data_is_valid(self):
        self.assertEqual(self.errors(), [])

    def test_external_cannot_be_reference_software(self):
        imps = copy.deepcopy(IMPS)
        imps["entries"][0]["evidence"].append(ev(category="reference-software"))
        self.assertTrue(any("cannot be MPEG reference software" in e for e in self.errors(imps)))

    def test_external_cannot_be_conformance(self):
        for cat in ("conformance-validator", "conformance-assets"):
            imps = copy.deepcopy(IMPS)
            imps["entries"][0]["evidence"].append(ev(category=cat, provider="other"))
            with self.subTest(cat=cat):
                self.assertTrue(any("cannot be MPEG reference software" in e for e in self.errors(imps)))

    def test_gitlab_evidence_cannot_be_verified(self):
        imps = copy.deepcopy(IMPS)
        imps["entries"][0]["evidence"].append(ev(category="reference-software", provider="mpeg-gitlab"))
        self.assertTrue(any("cannot be 'verified'" in e for e in self.errors(imps)))

    def test_every_register_entry_needs_evidence_entry(self):
        imps = copy.deepcopy(IMPS)
        imps["entries"].pop()
        self.assertTrue(any("has no evidence entry" in e for e in self.errors(imps)))

    def test_identifier_must_match_register(self):
        imps = copy.deepcopy(IMPS)
        imps["entries"][0]["identifier"] = "MPEG_other"
        self.assertTrue(any("!= register" in e for e in self.errors(imps)))

    def test_unknown_register_id(self):
        imps = copy.deepcopy(IMPS)
        extra = copy.deepcopy(imps["entries"][0])
        extra["id"] = 999
        imps["entries"].append(extra)
        self.assertTrue(any("not in the public register" in e for e in self.errors(imps)))

    def test_url_with_query_or_credential_rejected(self):
        for url in ("https://git.mpeg.expert/x?private_token=abc", "https://user:pw@example.org/x", "https://h/token=abc"):
            imps = copy.deepcopy(IMPS)
            imps["entries"][0]["evidence"].append(ev(url=url))
            with self.subTest(url=url):
                self.assertNotEqual(self.errors(imps), [])

    def test_repository_contact_without_email(self):
        repos = copy.deepcopy(REPOS)
        repos["repositories"][0]["responsible"] = "someone@example.org"
        self.assertNotEqual(self.errors(repos=repos), [])

    def test_gitlab_repository_cannot_be_public_or_verified(self):
        repos = copy.deepcopy(REPOS)
        gl = next(r for r in repos["repositories"] if r["host"] == "mpeg-gitlab")
        gl["access"] = "public"
        gl["audit"]["status"] = "verified"
        errs = self.errors(repos=repos)
        self.assertTrue(any("require an MPEG account" in e for e in errs))
        self.assertTrue(any("cannot be 'verified'" in e for e in errs))

    def test_non_public_register_entry_refused(self):
        reg = copy.deepcopy(REG)
        reg["extensions"][0]["publication"]["eligibility"] = "restricted"
        self.assertTrue(any("not public" in e for e in self.errors(reg=reg)))


class Deliverables(unittest.TestCase):
    def test_external_evidence_never_counts(self):
        imp = {"evidence": [ev(category="external-implementation"), ev(category="external-validator")]}
        d = env.deliverables(imp)
        self.assertEqual({s for s, _ in d.values()}, {"unknown"})

    def test_best_status_order(self):
        self.assertEqual(env.best([ev(status="not-found"), ev(status="in-review")]), "in-review")
        self.assertEqual(env.best([ev(status="claimed"), ev(status="verified")]), "verified")
        self.assertEqual(env.best([]), "unknown")

    def test_official_evidence_counts(self):
        imp = {"evidence": [ev(category="reference-software", provider="iso")]}
        self.assertEqual(env.deliverables(imp)["reference-software"][0], "verified")


class Views(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, _, _ = env.outputs(ROOT, "2026-12-11")

    def test_one_view_per_register_entry(self):
        views = [p for p in self.files if p.startswith("docs/extensions/") and not p.endswith("README.md")]
        self.assertEqual(len(views), len(REG["extensions"]))

    def test_views_separate_external_experience(self):
        for p, t in self.files.items():
            if p.startswith("docs/extensions/") and not p.endswith("README.md"):
                with self.subTest(view=p):
                    self.assertIn("## External implementation experience", t)
                    self.assertIn("not** MPEG reference software", t)
                    self.assertTrue(t.startswith("<!--\nSPDX-FileCopyrightText"))

    def test_readme_blocks_filled(self):
        t = self.files["README.md"]
        for b in env.BLOCKS:
            begin = env.MARK.format("BEGIN", b)
            self.assertIn(begin, t)
            self.assertNotIn(begin + "\n" + env.MARK.format("END", b), t)

    def test_missing_markers_raise(self):
        with self.assertRaises(env.EnvError):
            env.replace_blocks("no markers", {"REGISTER": "x"})

    def test_committed_views_are_fresh(self):
        self.assertEqual(env.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()


class ReviewFollowUps(unittest.TestCase):
    """Edge cases found by the independent review of the contributor views."""

    def test_spec_categories_only_from_mpeg_sources(self):
        for prov, cat in (("5g-mag", "schema"), ("other", "example"), ("khronos", "example"), ("5g-mag", "test-scenario")):
            imps = copy.deepcopy(IMPS)
            imps["entries"][0]["evidence"].append(ev(category=cat, provider=prov))
            with self.subTest(prov=prov, cat=cat):
                self.assertTrue(any("schemas, examples and test scenarios" in e
                                    for e in env.validate(REG, imps, REPOS, SCHEMAS)))
        imps = copy.deepcopy(IMPS)
        imps["entries"][0]["evidence"].append(ev(category="schema", provider="khronos"))
        self.assertEqual(env.validate(REG, imps, REPOS, SCHEMAS), [])

    def test_kind_label_uses_provider_and_category(self):
        self.assertEqual(env.kind_label(ev(category="schema", provider="iso")), "MPEG deliverable (ISO/IEC)")
        self.assertEqual(env.kind_label(ev(category="conformance-validator", provider="mpeg-github", status="in-review")),
                         "MPEG repository (in review)")
        self.assertEqual(env.kind_label(ev(category="schema", provider="5g-mag")), "External experience")
        self.assertEqual(env.kind_label(ev()), "External experience")

    def test_readme_never_labels_pull_request_as_deliverable(self):
        block = env.readme_blocks(REG, IMPS, REPOS, "2026-12-11")["IMPLEMENTATIONS"]
        for line in block.splitlines():
            if line.startswith("| ") and ("pull request" in line.lower() or "PR #" in line):
                self.assertNotIn("MPEG deliverable", line)

    def test_url_with_table_breaking_characters_rejected(self):
        for bad in ("https://example.org/a|b", "https://example.org/a(b)", "https://example.org/<x>"):
            imps = copy.deepcopy(IMPS)
            imps["entries"][0]["evidence"].append(ev(url=bad))
            with self.subTest(url=bad):
                self.assertTrue(env.validate(REG, imps, REPOS, SCHEMAS))

    def test_is_generated(self):
        files, _, _ = env.outputs(ROOT, "2026-12-11")
        for p, t in files.items():
            if p.startswith("docs/extensions/"):
                self.assertTrue(env.is_generated(t), p)
        self.assertFalse(env.is_generated("# Hand-written notes\n\nGenerated 2026-12-11 by `tools/environment.py`\n"))

    def test_write_mode_keeps_hand_written_page(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for d in ("registry", "docs"):
                shutil.copytree(ROOT / d, root / d)
            shutil.copyfile(ROOT / "README.md", root / "README.md")
            note = root / "docs/extensions/notes.md"
            note.write_text("# Notes\n", encoding="utf-8")
            stale = root / "docs/extensions/MPEG_retired.md"
            stale.write_text(env.SPDX_MD + "# MPEG_retired\n\nGenerated 2026-01-01 by `tools/environment.py` from x\n",
                             encoding="utf-8")
            self.assertEqual(env.main(["--root", str(root), "--today", "2026-12-11"]), 1)
            self.assertTrue(note.exists())
            self.assertFalse(stale.exists())

    def test_root_argument_used_for_package_detection(self):
        e = next(x for x in REG["extensions"] if (x.get("source") or {}).get("path"))
        imp = next(i for i in IMPS["entries"] if i["id"] == e["id"])
        here = env.extension_view(e, imp, "2026-12-11", ROOT)
        elsewhere = env.extension_view(e, imp, "2026-12-11", ROOT / "does-not-exist")
        self.assertIn("Public extension package in this repository", here)
        self.assertNotIn("Public extension package in this repository", elsewhere)


class PreviewGuard(unittest.TestCase):
    """The preview tool never empties a folder it did not create."""

    @classmethod
    def setUpClass(cls):
        import preview
        cls.preview = preview

    def test_refuses_repository_parents_home_and_root(self):
        p = self.preview
        for out in (p.ROOT, p.ROOT / "docs", p.ROOT.parent, Path.home(), Path(p.ROOT.anchor)):
            with self.subTest(out=out):
                self.assertIsNotNone(p.unsafe_out(out.resolve()))

    def test_refuses_foreign_non_empty_folder_and_accepts_own(self):
        import tempfile
        p = self.preview
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            self.assertIsNone(p.unsafe_out(out))  # does not exist yet
            out.mkdir()
            self.assertIsNone(p.unsafe_out(out))  # empty
            (out / "keep.txt").write_text("x", encoding="utf-8")
            self.assertIsNotNone(p.unsafe_out(out))  # foreign content
            (out / p.MARKER).write_text("x", encoding="utf-8")
            self.assertIsNone(p.unsafe_out(out))  # written by an earlier run

    def test_absolute_and_escaping_links_are_missing(self):
        p = self.preview
        for url in ("/README.md", "C:/x.md", "../../outside.md"):
            missing = []
            p.rewrite_links(f'<a href="{url}">x</a>', "docs/part24.md", {"README.md"}, set(), missing)
            with self.subTest(url=url):
                self.assertEqual(len(missing), 1)


class ContributorViews(unittest.TestCase):
    """Catalogue, missing-deliverable and Khronos views."""

    @classmethod
    def setUpClass(cls):
        cls.files, _, _ = env.outputs(ROOT, "2026-12-11")

    def test_catalogue_lists_every_entry_with_summary_column(self):
        page = self.files["docs/extensions/README.md"]
        self.assertIn("| Extension | What it does | Specification | Published schema | Khronos |", page)
        for e in REG["extensions"]:
            self.assertIn(f"]({env.view_file(e)})", page)

    def test_gaps_page_counts_only_missing_or_unverified(self):
        page = self.files["docs/gaps.md"]
        by_id = {i["id"]: i for i in IMPS["entries"]}
        for e in REG["extensions"]:
            d = env.deliverables(by_id[e["id"]])
            missing = any(d[c][0] in env.MISSING for c, _, _ in env.DELIVERABLES)
            self.assertEqual(f"[{env.display_name(e)}](extensions/{env.view_file(e)}) |" in page, missing, e["id"])

    def test_khronos_page_links_prefix_registration(self):
        page = self.files["docs/khronos-status.md"]
        self.assertIn(env.COMMUNITY_PR.format(11), page)
        self.assertEqual(page.count("](extensions/"), len(REG["extensions"]))

    def test_review_comment_kind_is_rendered_not_called_a_request(self):
        kh = {"verified": "2026-12-13", "prefix": {"name": "MPEG", "state": "merged", "pr": 11,
                                                   "url": env.COMMUNITY_PR.format(11)},
              "submissions": [{"title": "t", "pr": 14, "url": env.COMMUNITY_PR.format(14), "state": "open",
                               "review_state": "awaiting-review", "scope": "s",
                               "reviews": [{"date": "2026-12-12", "url": "https://example.org/c", "topic": "x",
                                            "kind": "suggestion", "comment": "Suggested y.", "status": "addressed"}]}],
              "timeline": {"migration_deadline": None}, "guidance": []}
        text = "\n".join(env.khronos_summary(kh))
        self.assertIn("(suggestion): Suggested y.", text)
        self.assertNotIn("change request", text)
        kh["submissions"][0]["reviews"][0]["kind"] = "change-request"
        self.assertIn("(formal change request)", "\n".join(env.khronos_summary(kh)))

    def test_review_comments_are_nested_by_four_spaces(self):
        # the site renderer (Python-Markdown) nests a list item only when it is indented by 4 spaces
        nested = [ln for ln in self.files["docs/khronos-status.md"].splitlines() if ln.lstrip().startswith("- Review comment")]
        self.assertTrue(nested)
        for ln in nested:
            self.assertTrue(ln.startswith("    - Review comment"), repr(ln[:40]))

    def test_extension_page_labels_review_comments_by_review_state(self):
        e = next(x for x in REG["extensions"] if (x.get("lifecycle") or {}).get("submission", {}).get("requested_changes"))
        page = self.files[f"docs/extensions/{env.view_file(e)}"]
        self.assertIn("- Review comments: ", page)
        self.assertNotIn("- Requested changes: ", page)


try:
    import markdown  # noqa: F401  (preview dependency; not installed in CI)
    HAVE_MARKDOWN = True
except ImportError:
    HAVE_MARKDOWN = False


@unittest.skipUnless(HAVE_MARKDOWN, "preview dependency (tools/requirements-preview.txt) not installed")
class PortablePreview(unittest.TestCase):
    def test_portable_copy_embeds_dashboard_and_navigation(self):
        import tempfile
        import preview
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site-copy"
            self.assertEqual(preview.main(["--out", str(out), "--portable"]), 0)
            self.assertTrue((out / "site/dashboard-data.js").read_text(encoding="utf-8").startswith("window.MPEG_SD_DASHBOARD = {"))
            self.assertIn('<script src="dashboard-data.js"></script>', (out / "site/index.html").read_text(encoding="utf-8"))
            self.assertTrue((out / "VIEWING.txt").is_file() and (out / "assets/preview.js").is_file())
            page = (out / "docs/gaps.html").read_text(encoding="utf-8")
            self.assertIn('class="here">Missing deliverables</a>', page)
            self.assertIn('src="../assets/preview.js"', page)


@unittest.skipUnless(HAVE_MARKDOWN, "preview dependency (tools/requirements-preview.txt) not installed")
class PublicSiteBuild(unittest.TestCase):
    COMMIT = "0123456789abcdef0123456789abcdef01234567"

    def test_publish_header_and_github_links(self):
        import tempfile
        import preview
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            self.assertEqual(preview.main(["--out", str(out), "--publish", "--commit", self.COMMIT, "--check"]), 0)
            page = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn("Public entry point for ISO/IEC 23090-14 and 23090-24", page)
            self.assertIn("proposals to WG 3 and are not yet adopted", page)
            self.assertIn(f'href="https://github.com/MPEGGroup/Scene-Description/commit/{self.COMMIT}"', page)
            self.assertNotIn("Local preview", page)
            self.assertNotIn('name="robots"', page)
            self.assertFalse((out / "VIEWING.txt").exists())
            self.assertFalse((out / "site/dashboard-data.js").exists())
            # Folders and dot-folders are not served by a static host: they link to the commit on GitHub.
            self.assertIn(f"https://github.com/MPEGGroup/Scene-Description/tree/{self.COMMIT}/docs", page)
            self.assertIn(f"https://github.com/MPEGGroup/Scene-Description/blob/{self.COMMIT}/.github/", page)
            self.assertFalse(any(p.name.startswith(".") and p.name != preview.MARKER
                                 for p in out.rglob("*")), "no dot-folder content in the site")

    def test_publish_needs_full_commit_and_excludes_portable(self):
        import tempfile
        import preview
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "site")
            self.assertEqual(preview.main(["--out", out, "--publish"]), 2)
            self.assertEqual(preview.main(["--out", out, "--publish", "--commit", "abc1234"]), 2)
            self.assertEqual(preview.main(["--out", out, "--publish", "--portable", "--commit", self.COMMIT]), 2)

    def test_local_preview_banner_unchanged_in_meaning(self):
        import tempfile
        import preview
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            self.assertEqual(preview.main(["--out", str(out), "--branch", "x"]), 0)
            self.assertIn("Local preview", (out / "index.html").read_text(encoding="utf-8"))

    def test_publish_dashboard_notice_and_back_link(self):
        import tempfile
        import preview
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            self.assertEqual(preview.main(["--out", str(out), "--publish", "--commit", self.COMMIT]), 0)
            page = (out / "site/index.html").read_text(encoding="utf-8")
            self.assertIn('<div class="site-notice" role="note"><details class="notice">', page)
            self.assertIn("Public entry point for ISO/IEC 23090-14 and 23090-24", page)  # full text in the detail
            self.assertIn('<a href="../index.html">Back to the public entry point</a>', page)
            self.assertIn(".site-notice{", (out / "site/dashboard.css").read_text(encoding="utf-8"))
            self.assertNotIn("site-notice", (preview.ROOT / "site/dashboard.css").read_text(encoding="utf-8"))
