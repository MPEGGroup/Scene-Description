# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Issues and feedback (WP-I): navigation, contextual issue links, forms, labels, classification, project."""
import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import yaml

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import bootstrap_github as bg  # noqa: E402
import environment  # noqa: E402
import issue_check  # noqa: E402
import issue_links  # noqa: E402
import preview  # noqa: E402
import project_sync as ps  # noqa: E402

TEMPLATES = ROOT / ".github/ISSUE_TEMPLATE"
REGISTER = yaml.safe_load((ROOT / "registry/extensions.yaml").read_text(encoding="utf-8"))
FORMS = issue_check.forms(ROOT)


def template(name):
    return yaml.safe_load((TEMPLATES / name).read_text(encoding="utf-8"))


class Navigation(unittest.TestCase):
    def test_feedback_is_prominent(self):
        self.assertEqual(preview.NAV[1], ("docs/feedback.html", "Issues & feedback"))
        self.assertIn("feedback", preview.nav_class("docs/feedback.html", "index.html"))
        self.assertEqual(preview.nav_class("docs/feedback.html", "docs/feedback.html"), ' class="feedback here"')
        self.assertEqual(preview.nav_class("index.html", "docs/gaps.html"), "")
        self.assertIn("nav.top a.feedback", preview.CSS)

    def test_entry_point_links_the_page(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        start = readme[readme.index("## Start here"):readme.index("## 1 Introduction")]
        self.assertIn("[Issues and feedback](docs/feedback.md)", start.splitlines()[4])

    def test_feedback_page_lists_every_form(self):
        page = (ROOT / "docs/feedback.md").read_text(encoding="utf-8")
        for p in sorted(TEMPLATES.glob("[0-9]*.yml")):
            with self.subTest(form=p.name):
                self.assertIn(f"issues/new?template={p.name})", page)
        self.assertIn("## Which form", page)


class ContextualLinks(unittest.TestCase):
    def test_every_linked_form_has_the_prefilled_fields(self):
        for name, prefix, _text, _why in issue_links.CONTEXT_FORMS:
            with self.subTest(form=name):
                t = template(name)
                self.assertIn("extension", [el.get("id") for el in t["body"]])
                self.assertEqual(t["title"].removesuffix("MPEG_"), prefix, "the link keeps the form title prefix")

    def test_url_is_encoded_and_prefilled(self):
        u = urlparse(issue_links.new_issue_url("03-technical-defect.yml", "MPEG_media", "[Defect] "))
        q = parse_qs(u.query)
        self.assertEqual(q, {"template": ["03-technical-defect.yml"], "title": ["[Defect] MPEG_media: "],
                             "extension": ["MPEG_media"]})
        self.assertNotIn("labels", q, "labels are set by the form, never by the link")
        s = parse_qs(urlparse(issue_links.search_url("MPEG_media")).query)["q"][0]
        self.assertEqual(s, 'is:issue is:open ("MPEG_media" OR label:"ext:MPEG_media")')

    def test_every_extension_page_has_the_section(self):
        issues = environment.migration_issues(ROOT)
        for e in REGISTER["extensions"]:
            page = (ROOT / "docs/extensions" / environment.view_file(e)).read_text(encoding="utf-8")
            with self.subTest(entry=e["id"]):
                self.assertIn("## Issues and feedback", page)
                self.assertIn(f"extension={e['identifier']}", page)
                if e["id"] in issues:
                    self.assertIn(f"/issues/{issues[e['id']]})", page)

    def test_migration_issues_match_the_contributor_register(self):
        doc = yaml.safe_load((ROOT / "registry/contributors.yaml").read_text(encoding="utf-8"))
        expected = {n: p["issue"] for p in doc["packages"] if p.get("issue") for n in p["register_entries"]}
        self.assertEqual(environment.migration_issues(ROOT), expected)
        self.assertEqual(len(set(expected.values())), 12)


class FormsAndLabels(unittest.TestCase):
    def test_new_forms_follow_the_conventions(self):
        for name in ("14-validator.yml", "15-feedback.yml"):
            with self.subTest(form=name):
                t = template(name)
                ids = [el.get("id") for el in t["body"]]
                self.assertEqual(t["body"][0]["type"], "markdown")
                self.assertIn("This repository is public", t["body"][0]["attributes"]["value"])
                self.assertEqual(ids[1], "publication")
                self.assertTrue(any(lab.startswith("form:") for lab in t["labels"]))
                self.assertTrue(any(lab.startswith("type:") for lab in t["labels"]))
                self.assertTrue((TEMPLATES / name).read_text(encoding="utf-8").startswith("# SPDX-FileCopyrightText"))

    def test_every_form_label_exists_in_the_label_set(self):
        labels_doc = yaml.safe_load((ROOT / ".github/labels.yml").read_text(encoding="utf-8"))
        names = {x["name"] for x in bg.plan_labels(labels_doc, REGISTER)}
        for p in sorted(TEMPLATES.glob("[0-9]*.yml")):
            for lab in template(p.name)["labels"]:
                with self.subTest(form=p.name, label=lab):
                    self.assertIn(lab, names)

    def test_completeness_check_knows_the_new_forms(self):
        self.assertIn("validator", FORMS)
        self.assertIn("feedback", FORMS)

    def test_forms_respect_github_form_syntax(self):
        # GitHub rejects a whole form (it falls back to a blank issue and leaves it out of the chooser) when a
        # dropdown option is the reserved word "None" in any case, or when options or ids repeat. Seen live on
        # 2026-12-15 for forms 07 and 08 (option "none").
        for p in sorted(TEMPLATES.glob("[0-9]*.yml")):
            body = template(p.name)["body"]
            ids = [el["id"] for el in body if "id" in el]
            with self.subTest(form=p.name):
                self.assertEqual(len(ids), len(set(ids)), "ids are unique")
            for el in body:
                if el.get("type") != "dropdown":
                    continue
                options = [str(o) for o in el["attributes"]["options"]]
                with self.subTest(form=p.name, field=el.get("id")):
                    self.assertNotIn("none", [o.strip().casefold() for o in options], "'None' is reserved")
                    self.assertEqual(len(options), len(set(options)), "options are unique")


def issue(number, form=None, ext="", labels=(), state="OPEN", body=None):
    labs = [{"name": f"form:{form}"}] if form else []
    labs += [{"name": x} for x in labels]
    if body is None and form:
        label = next(el["attributes"]["label"] for el in FORMS[form]["body"] if el.get("id") == "extension")
        body = f"### {label}\n\n{ext}\n"
    return {"number": number, "url": f"https://github.com/o/r/issues/{number}", "state": state, "labels": labs,
            "milestone": {"title": "MPEG#157"}, "body": body or ""}


class Classification(unittest.TestCase):
    INDEX = ps.register_index(ROOT)

    def test_every_form_has_an_area_and_the_project_offers_it(self):
        project = yaml.safe_load((ROOT / ".github/project.yml").read_text(encoding="utf-8"))
        area = next(f for f in project["fields"] if f["name"] == "Area")
        self.assertEqual(set(ps.AREA), set(FORMS))
        self.assertLessEqual(set(ps.AREA.values()), set(area["options"]))

    def test_project_has_the_required_views(self):
        project = yaml.safe_load((ROOT / ".github/project.yml").read_text(encoding="utf-8"))
        names = {v["name"] for v in project["views"]}
        self.assertLessEqual({"Extensions", "Migration", "Validator", "Conformance and implementations",
                              "Meeting cycle"}, names)

    def test_only_register_identifiers_are_labelled(self):
        c = ps.classify(issue(1, "technical-defect", "MPEG_media, MPEG_made_up"), self.INDEX, FORMS)
        self.assertEqual(c["extensions"], ["MPEG_media"])
        self.assertEqual(c["unknown"], ["MPEG_made_up"])
        self.assertEqual(c["add_labels"], ["ext:MPEG_media"])
        self.assertEqual(c["fields"]["Area"], "defect")

    def test_existing_label_is_not_added_again_and_body_outside_the_field_is_ignored(self):
        body = "### Extension identifier(s)\n\nMPEG_anchor\n\n### Defect\n\nMPEG_media is also mentioned\n"
        c = ps.classify(issue(2, "technical-defect", labels=["ext:MPEG_anchor"], body=body), self.INDEX, FORMS)
        self.assertEqual(c["extensions"], ["MPEG_anchor"])
        self.assertEqual(c["add_labels"], [])

    def test_no_form_no_area(self):
        c = ps.classify(issue(3, body="MPEG_media is broken"), self.INDEX, FORMS)
        self.assertEqual((c["extensions"], c["fields"]), ([], {}))

    def test_closed_issues_get_no_actions(self):
        actions, _ = ps.plan([issue(4, "feedback", "MPEG_media", state="CLOSED")], self.INDEX, FORMS)
        self.assertEqual(actions, [])

    def test_plan_with_project(self):
        project = {"id": "P", "fields": {"Area": {"id": "FA", "options": {"defect": "o1"}},
                                         "Extension": {"id": "FE", "options": None}},
                   "items": {"https://github.com/o/r/issues/6": {"id": "I6", "Area": "defect",
                                                                  "Extension": "MPEG_media"}}}
        issues = [issue(5, "technical-defect", "MPEG_media"), issue(6, "technical-defect", "MPEG_media",
                                                                    labels=["ext:MPEG_media"]),
                  issue(7, "feedback", "MPEG_media")]
        actions, _ = ps.plan(issues, self.INDEX, FORMS, project)
        self.assertIn(("add-item", 5, "https://github.com/o/r/issues/5"), actions)
        self.assertIn(("set-field", 5, "Area=defect"), actions)
        self.assertIn(("set-field", 5, "Extension=MPEG_media"), actions)
        self.assertFalse([a for a in actions if a[1] == 6], "item already up to date")
        self.assertNotIn(("set-field", 7, "Area=feedback"), actions, "option missing in the project: not created")
        self.assertFalse([a for a in actions if a[2].startswith("Stage=")], "field missing in the project")

    def test_open_pull_requests_become_coordination_items(self):
        project = {"id": "P", "fields": {}, "items": {"https://github.com/o/r/pull/9": {"id": "I9"}}}
        prs = [{"number": 8, "url": "https://github.com/o/r/pull/8", "state": "OPEN"},
               {"number": 9, "url": "https://github.com/o/r/pull/9", "state": "OPEN"},
               {"number": 10, "url": "https://github.com/o/r/pull/10", "state": "MERGED"}]
        actions, _ = ps.plan([], self.INDEX, FORMS, project, prs)
        self.assertEqual(actions, [("add-item", 8, "https://github.com/o/r/pull/8")])
        self.assertEqual(ps.plan([], self.INDEX, FORMS, None, prs)[0], [], "no project: no items")

    def test_apply_uses_only_additive_calls(self):
        class FakeGh:
            def __init__(self):
                self.calls = []

            def add_label(self, repo, n, label):
                self.calls.append(("label", n, label))

            def add_item(self, owner, number, url):
                self.calls.append(("item", url))
                return "NEW"

            def set_field(self, project, item_id, name, value):
                self.calls.append(("field", item_id, name, value))

        gh = FakeGh()
        project = {"id": "P", "fields": {}, "items": {}}
        issues = [issue(5, "technical-defect", "MPEG_media")]
        ps.apply([("add-label", 5, "ext:MPEG_media"), ("add-item", 5, issues[0]["url"]),
                  ("set-field", 5, "Area=defect")], gh, "o/r", "o", 1, project, issues)
        self.assertEqual(gh.calls, [("label", 5, "ext:MPEG_media"), ("item", issues[0]["url"]),
                                    ("field", "NEW", "Area", "defect")])
        self.assertFalse([m for m in dir(ps.Gh) if re.search(r"remove|delete|close|edit_body", m)])

    def test_apply_needs_confirmation_and_live_issues(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            f = Path(t) / "issues.json"
            f.write_text("[]", encoding="utf-8")
            self.assertEqual(ps.main(["--repo", "o/r", "--apply"]), 2)
            self.assertEqual(ps.main(["--repo", "o/r", "--apply", "--confirm", "x/y"]), 2)
            self.assertEqual(ps.main(["--repo", "o/r", "--apply", "--confirm", "o/r", "--issues", str(f)]), 2)
            self.assertEqual(ps.main(["--issues", str(f), "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
