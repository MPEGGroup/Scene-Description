# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Tests for the operations platform (docs/operations.md, docs/lifecycle.md, docs/automation.md):
lifecycle guards, dashboard publication safety, issue completeness, PR gate, bootstrap
idempotency (fake GitHub), deadlines, dependencies, Khronos monitor, schema check,
traceability and workflow policy. No network access; no GitHub writes.

    python -I -m unittest discover -s tools/tests -v
"""
import copy
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path

import yaml

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import bootstrap_github as bg  # noqa: E402
import dashboard  # noqa: E402
import deadlines  # noqa: E402
import deps_check  # noqa: E402
import issue_check  # noqa: E402
import khronos_monitor as km  # noqa: E402
import lifecycle  # noqa: E402
import pr_gate  # noqa: E402
import schema_check  # noqa: E402
import traceability  # noqa: E402

TODAY = dt.date(2026, 12, 10)


def load(p):
    return yaml.safe_load((ROOT / p).read_text(encoding="utf-8"))


REG = load("registry/extensions.yaml")
MODEL_DOC = load("registry/lifecycle.yaml")
MODEL = lifecycle.Model(MODEL_DOC)
MS = load("registry/milestones.yaml")


def entry(identifier):
    return copy.deepcopy(next(e for e in REG["extensions"] if e["identifier"] == identifier))


def satisfy(e, upto):
    """Make entry `e` meet every requirement of stages up to and including `upto`."""
    lc = e["lifecycle"]
    lc["blocked"] = None
    lc.setdefault("checklist", {})
    lc["approvals"] = list(lc.get("approvals") or [])
    for sid in MODEL.stages[: MODEL.index(upto) + 1]:
        req = MODEL.by_id[sid].get("requires") or {}
        for c in req.get("checklist", []):
            lc["checklist"][c] = {"done": True, "evidence": "test"}
        for g in req.get("approvals", []):
            lc["approvals"].append({"gate": g, "record": "WG 3 N0000 (test)", "date": "2026-01-01"})
        for dim, allowed in (req.get("dimensions") or {}).items():
            if lc.get(dim) not in allowed:
                lc[dim] = allowed[-1] if dim != "khronos" else allowed[0]
        for f in req.get("fields", []):
            if f == "incorporated_meeting":
                lc["incorporated_meeting"] = lc.get("incorporated_meeting") or 150
            elif f.startswith("submission."):
                sub = lc.setdefault("submission", {})
                if f == "submission.cla.status":
                    sub.setdefault("cla", {})["status"] = "accepted"
                else:
                    sub[f.split(".", 1)[1]] = "x"
    return e


def proposal():
    e = entry("MPEG_media")
    e.update(id=999, identifier="MPEG_simulated_example", name="MPEG_simulated_example", dependencies=[])
    e["lifecycle"] = {"stage": "proposed", "blocked": None, "mpeg_approval": None, "publication": None, "khronos": None,
                      "implementation": None, "conformance": None, "validator": None, "incorporated_meeting": None,
                      "checklist": {"proposal_issue": {"done": True, "evidence": "issue #0 (simulated)"}}, "approvals": []}
    return e


# ------------------------------------------------------------------ lifecycle

class Lifecycle(unittest.TestCase):
    def test_register_consistent(self):
        self.assertEqual(lifecycle.check(REG, MODEL), [])

    def test_requirement_refs_resolve(self):
        self.assertEqual(lifecycle.check_requirement_refs(MODEL_DOC, load("registry/requirements.yaml")), [])

    def test_proposal_needs_checklist_and_approval(self):
        ok, why = lifecycle.transition(proposal(), MODEL, "tuc")
        self.assertFalse(ok)
        self.assertTrue(any("WG 3" in r or "approv" in r.lower() for r in why), why)

    def test_proposal_allowed_after_guards(self):
        e = satisfy(proposal(), "tuc")
        ok, why = lifecycle.transition(e, MODEL, "tuc")
        self.assertTrue(ok, why)

    def test_no_skipping(self):
        e = satisfy(proposal(), "development")
        ok, why = lifecycle.transition(e, MODEL, "development")
        self.assertFalse(ok)
        self.assertTrue(any("skipped" in r for r in why))

    def test_blocked_refuses_forward(self):
        e = satisfy(entry("MPEG_haptic_material"), "khronos-submitted")
        e["lifecycle"]["stage"] = "published"
        e["lifecycle"]["blocked"] = {"reason_class": "normative-discrepancy", "refs": ["test"]}
        ok, why = lifecycle.transition(e, MODEL, "khronos-submitted")
        self.assertFalse(ok)
        self.assertEqual(lifecycle.readiness(e, MODEL)[0], "blocked")

    def test_submission_fields_required(self):
        e = satisfy(entry("MPEG_node_avatar"), "khronos-submitted")
        e["lifecycle"]["stage"] = "published"
        e["lifecycle"]["submission"]["pr_url"] = None
        ok, why = lifecycle.transition(e, MODEL, "khronos-submitted")
        self.assertFalse(ok)
        self.assertTrue(any("submission.pr_url" in r for r in why))

    def test_backward_needs_wg3_decision(self):
        e = satisfy(entry("MPEG_media"), "published")
        e["lifecycle"]["stage"] = "published"
        self.assertFalse(lifecycle.transition(e, MODEL, "development")[0])
        e["lifecycle"]["approvals"].append({"gate": "wg3-stage", "record": "N0000", "for_transition": "development"})
        self.assertTrue(lifecycle.transition(e, MODEL, "development")[0])

    def test_approval_without_record_does_not_count(self):
        e = satisfy(proposal(), "tuc")
        for a in e["lifecycle"]["approvals"]:
            a["record"] = None
        self.assertFalse(lifecycle.transition(e, MODEL, "tuc")[0])

    def test_null_dimension_is_not_evidence(self):
        e = satisfy(entry("MPEG_media"), "maintained")
        e["lifecycle"]["stage"] = "khronos-hosted"
        e["lifecycle"]["conformance"] = None
        ok, why = lifecycle.transition(e, MODEL, "maintained")
        self.assertFalse(ok)


# ------------------------------------------------------------------ dashboard

class Dashboard(unittest.TestCase):
    def test_builds_from_public_register(self):
        d = dashboard.build(REG, MODEL, MS, TODAY)
        self.assertEqual(len(d["entries"]), len(REG["extensions"]))

    def test_refuses_non_public_entry(self):
        doc = copy.deepcopy(REG)
        doc["extensions"][0]["publication"]["eligibility"] = "restricted"
        with self.assertRaises(dashboard.PublicationError):
            dashboard.build(doc, MODEL, MS, TODAY)

    def test_projection_is_allow_listed(self):
        doc = copy.deepcopy(REG)
        doc["extensions"][0]["internal_note"] = "SECRET-CANARY"
        doc["extensions"][0]["lifecycle"]["provenance"] = "SECRET-CANARY"
        d = dashboard.build(doc, MODEL, MS, TODAY)
        self.assertNotIn("SECRET-CANARY", json.dumps(d))

    def test_site_has_no_external_resources_or_innerhtml(self):
        self.assertNotRegex(dashboard.SITE_JS, r"\.(innerHTML|outerHTML)\b|insertAdjacentHTML|document\.write|\beval\(")
        self.assertIsNone(re.search(r"<(script|link)[^>]+(src|href)=\"https?:", dashboard.SITE_HTML))
        self.assertIn("Content-Security-Policy", dashboard.SITE_HTML)

    def test_generated_files_fresh(self):
        r = subprocess.run([sys.executable, "-I", str(TOOLS / "dashboard.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# ------------------------------------------------------------------ issue forms

def filled(form, skip=None):
    parts = []
    for el in form["body"]:
        if el["type"] == "markdown":
            continue
        label = el["attributes"]["label"]
        if el.get("id") == skip:
            val = "_No response_"
        elif el["type"] == "checkboxes":
            val = "\n".join(f"- [X] {o['label']}" for o in el["attributes"]["options"])
        elif el["type"] == "dropdown":
            opts = el["attributes"]["options"]
            val = ", ".join(opts[:2]) if el["attributes"].get("multiple") else opts[0]
        elif el.get("id") in ("incorporated_meeting", "register_entry"):
            val = "156"
        else:
            val = "Test value"
        parts.append(f"### {label}\n\n{val}\n")
    return "\n".join(parts)


class IssueForms(unittest.TestCase):
    FORMS = issue_check.forms(ROOT)

    def test_thirteen_forms(self):
        self.assertEqual(len(self.FORMS), 13, sorted(self.FORMS))

    def test_complete_forms_pass(self):
        for name, form in self.FORMS.items():
            with self.subTest(form=name):
                res = issue_check.check(filled(form), [f"form:{name}"], ROOT)
                self.assertTrue(res["complete"], res["missing"])

    def test_missing_required_field_fails(self):
        for name, form in self.FORMS.items():
            req = [el for el in form["body"] if el["type"] not in ("markdown", "checkboxes")
                   and (el.get("validations") or {}).get("required")]
            if not req:
                continue
            with self.subTest(form=name):
                res = issue_check.check(filled(form, skip=req[0]["id"]), [f"form:{name}"], ROOT)
                self.assertFalse(res["complete"])

    def test_privacy_warnings_do_not_echo(self):
        form = self.FORMS["technology-proposal"]
        body = filled(form) + "\ncontact jane.doe@example.org https://dms.mpeg.expert/doc"
        res = issue_check.check(body, ["form:technology-proposal"], ROOT)
        self.assertEqual(len(res["warnings"]), 2)
        self.assertNotIn("jane.doe", json.dumps(res))

    def test_non_form_issue(self):
        self.assertIsNone(issue_check.check("hello", [], ROOT)["form"])


# ------------------------------------------------------------------ PR gate

def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


GOOD_BODY = "## Summary\n\nx\n\n## MPEG basis\n\neditorial\n\n- [x] All content is eligible for publication\n"


MAINT, OTHER, AUTHOR = 101, 202, 999
APPROVERS = {"ids": {MAINT: "maint"}, "self_confirmation": False}
_REVIEW_IDS = iter(range(1000, 10 ** 6))


def review(commit_id, login="maint", user_id=MAINT, state="COMMENTED",
           body="Checked the records.\n\nhuman-approval:confirmed\n", at=None, editor=None):
    """A review as the workflow writes it (GitHub review metadata); ids and times increase with each call."""
    i = next(_REVIEW_IDS)
    return {"id": i, "login": login, "user_id": user_id, "commit_id": commit_id, "state": state, "body": body,
            "submitted_at": at or f"2026-12-15T12:{(i // 60) % 60:02d}:{i % 60:02d}Z", "editor": editor,
            "edited_at": "2026-12-15T13:00:00Z" if editor else None}


def live(head, labels=("human-approval:confirmed",), author_id=AUTHOR):
    return {"head": head, "labels": list(labels), "author_id": author_id}

class PrGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        r = cls.repo = Path(cls.tmp.name)
        git(r, "init", "-q")
        git(r, "config", "user.email", "test@example.invalid")
        git(r, "config", "user.name", "test")
        (r / "registry").mkdir()
        (r / "docs").mkdir()
        for p in ("registry/extensions.yaml", "registry/lifecycle.yaml"):
            (r / p).write_bytes((ROOT / p).read_bytes())
        (r / "docs/x.md").write_text("x\n", encoding="utf-8")
        git(r, "add", "-A")
        git(r, "commit", "-qm", "base")
        cls.base = git(r, "rev-parse", "HEAD")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def commit(self, mutate):
        git(self.repo, "checkout", "-q", self.base)
        mutate(self.repo)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change")
        return git(self.repo, "rev-parse", "HEAD")

    def test_description_required(self):
        res = pr_gate.check(self.repo, None, None, "", [])
        self.assertFalse(res["pass"])
        self.assertGreaterEqual(len(res["problems"]), 3)

    def test_editorial_doc_change_needs_confirmation_label(self):
        head = self.commit(lambda r: (r / "docs/x.md").write_text("y\n", encoding="utf-8"))
        self.assertFalse(pr_gate.check(self.repo, self.base, head, GOOD_BODY, [])["pass"])
        self.assertTrue(pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL],
                                      [review(head)], APPROVERS, live(head))["pass"])

    def test_generated_contributor_view_is_not_a_procedure_change(self):
        def mutate(r):
            (r / "registry/contributors.yaml").write_text("packages: []\n", encoding="utf-8")
            (r / "docs/contributors.md").write_text("generated\n", encoding="utf-8")
        res = pr_gate.check(self.repo, self.base, self.commit(mutate), GOOD_BODY, [])
        self.assertEqual(res["consequential"], [], res)
        self.assertTrue(res["pass"], res)

    def test_hand_written_docs_stay_procedure_changes(self):
        for page in ("docs/dashboard.md", "docs/contributor-workflow.md", "docs/extensions.md"):
            with self.subTest(page=page):
                head = self.commit(lambda r, page=page: (r / page).write_text("x\n", encoding="utf-8"))
                res = pr_gate.check(self.repo, self.base, head, GOOD_BODY, [])
                self.assertTrue(any("procedure" in c["change"] for c in res["consequential"]), res)

    def test_restricted_file_always_fails(self):
        head = self.commit(lambda r: (r / "x.restricted.yaml").write_text("a: 1\n", encoding="utf-8"))
        self.assertFalse(pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL])["pass"])

    def test_stage_jump_fails_even_with_label(self):
        def mutate(r):
            d = yaml.safe_load((r / "registry/extensions.yaml").read_text(encoding="utf-8"))
            e = next(x for x in d["extensions"] if x["lifecycle"]["stage"] == "mpeg-approved")
            e["lifecycle"]["stage"] = "khronos-hosted"
            (r / "registry/extensions.yaml").write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8")
        head = self.commit(mutate)
        res = pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL])
        self.assertFalse(res["pass"])


# ------------------------------------------------------------------ bootstrap
    # Approval binding: the confirmation counts only for the head commit an approver reviewed.

    def doc_change(self, text):
        return self.commit(lambda r: (r / "docs/x.md").write_text(text, encoding="utf-8"))

    def gate(self, head, labels=(pr_gate.CONFIRM_LABEL,), reviews=(), approvers=APPROVERS, state="same"):
        st = live(head, labels) if state == "same" else state
        return pr_gate.check(self.repo, self.base, head, GOOD_BODY, list(labels),
                             None if reviews is None else list(reviews), approvers, st)

    def test_label_alone_does_not_confirm(self):
        head = self.doc_change("label only\n")
        res = self.gate(head)
        self.assertFalse(res["pass"])
        self.assertTrue(any("not bound to the head commit" in p for p in res["problems"]), res)

    def test_review_on_head_by_approver_confirms(self):
        head = self.doc_change("reviewed\n")
        self.assertTrue(self.gate(head, reviews=[review(head)])["pass"])
        self.assertTrue(self.gate(head, reviews=[review(head, state="APPROVED", login="Maint-renamed")])["pass"])

    def test_identity_is_the_account_id_not_the_login(self):
        head = self.doc_change("identity\n")
        self.assertFalse(self.gate(head, reviews=[review(head, user_id=OTHER)])["pass"], "re-registered login")
        self.assertFalse(self.gate(head, reviews=[review(head, user_id=None)])["pass"], "deleted account or bot")

    def test_push_after_review_invalidates_confirmation(self):
        reviewed = self.doc_change("reviewed\n")
        git(self.repo, "checkout", "-q", reviewed)
        (self.repo / "docs/x.md").write_text("changed after the review\n", encoding="utf-8")
        git(self.repo, "commit", "-qam", "push after review")
        pushed = git(self.repo, "rev-parse", "HEAD")
        self.assertTrue(self.gate(reviewed, reviews=[review(reviewed)])["pass"])
        self.assertFalse(self.gate(pushed, reviews=[review(reviewed)])["pass"])
        self.assertTrue(self.gate(pushed, reviews=[review(reviewed), review(pushed)])["pass"])

    def test_review_still_needs_the_current_label(self):
        head = self.doc_change("no label\n")
        self.assertFalse(self.gate(head, labels=(), reviews=[review(head)])["pass"])
        # a re-run repeats the old event payload with the label; the state read at run time decides
        res = pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL], [review(head)], APPROVERS,
                            live(head, labels=()))
        self.assertFalse(res["pass"], res)

    def test_head_changed_since_trigger_fails(self):
        head = self.doc_change("moved\n")
        res = self.gate(head, reviews=[review(head)], state=live(self.base))
        self.assertFalse(res["pass"])
        self.assertTrue(any("head changed" in p for p in res["problems"]), res)

    def test_reviews_that_do_not_bind(self):
        head = self.doc_change("probes\n")
        for r in (review(head, user_id=OTHER, login="someone-else"), review(head, state="DISMISSED"),
                  review(head, state="CHANGES_REQUESTED"), review(head, state="PENDING"),
                  review(head, body="looks fine"), review(head, body="not human-approval:confirmed yet"),
                  review(head, body="```\nhuman-approval:confirmed\n```"),
                  review(head, body="~~~text\nhuman-approval:confirmed\n~~~\nok"),
                  review(head, body="<!-- human-approval:confirmed -->"),
                  review(head, body="<!--\nhuman-approval:confirmed\n"),
                  review(head, body="    human-approval:confirmed"),
                  review(head, body="> human-approval:confirmed"),
                  review(head[:12]), review(None), {**review(head), "submitted_at": None}):
            with self.subTest(r=r):
                self.assertFalse(self.gate(head, reviews=[r])["pass"])
        self.assertTrue(self.gate(head, reviews=[review(head, body="ok\r\n  human-approval:confirmed\r\n")])["pass"])

    def test_latest_review_of_the_approver_decides(self):
        head = self.doc_change("latest\n")
        ok = review(head)
        cr = review(head, state="CHANGES_REQUESTED", body="please fix")
        self.assertFalse(self.gate(head, reviews=[ok, cr])["pass"])
        self.assertFalse(self.gate(head, reviews=[cr, ok][::-1])["pass"], "order is submitted_at, not list order")
        self.assertTrue(self.gate(head, reviews=[ok, cr, review(head)])["pass"])
        # dismissing the changes request does not revive the earlier confirmation
        self.assertFalse(self.gate(head, reviews=[ok, {**cr, "state": "DISMISSED"}])["pass"])
        # a later plain comment by the approver ("wait") also supersedes it
        self.assertFalse(self.gate(head, reviews=[ok, review(head, body="wait, one more check")])["pass"])
        # a changes request on an earlier commit after the confirmation also supersedes it
        self.assertFalse(self.gate(head, reviews=[ok, review(self.base, state="CHANGES_REQUESTED")])["pass"])
        # another person's review does not affect this approver's confirmation
        self.assertTrue(self.gate(head, reviews=[ok, review(head, user_id=OTHER, state="CHANGES_REQUESTED")])["pass"])

    def test_edited_by_someone_else_does_not_count(self):
        head = self.doc_change("edited\n")
        self.assertFalse(self.gate(head, reviews=[review(head, editor="other-maintainer")])["pass"])
        self.assertTrue(self.gate(head, reviews=[review(head, editor="MAINT")])["pass"], "edited by its author")
        self.assertFalse(self.gate(head, reviews=[{**review(head), "body": "edited: withdrawn", "editor": "maint"}])["pass"])
        # edited, but the editor is unknown (for example a deleted account): does not count
        self.assertFalse(self.gate(head, reviews=[{**review(head), "edited_at": "2026-12-15T13:00:00Z"}])["pass"])

    def test_self_confirmation_only_if_the_trusted_list_allows_it(self):
        head = self.doc_change("own pull request\n")
        mine = live(head, author_id=MAINT)
        self.assertFalse(self.gate(head, reviews=[review(head)], state=mine)["pass"])
        allowed = {**APPROVERS, "self_confirmation": True}
        self.assertTrue(self.gate(head, reviews=[review(head)], approvers=allowed, state=mine)["pass"])
        # unknown author: fails closed unless self-confirmation is allowed
        self.assertEqual(pr_gate.binding_reviews([review(head)], head, APPROVERS, None), set())
        self.assertEqual(pr_gate.binding_reviews([review(head)], head, allowed, None), {"maint"})

    def test_binding_needs_the_full_head_sha(self):
        head = self.doc_change("full sha\n")
        self.assertEqual(pr_gate.binding_reviews([review(head)], head[:12], APPROVERS), set())
        self.assertEqual(pr_gate.binding_reviews([review(head[:12])], head, APPROVERS), set())
        self.assertEqual(pr_gate.binding_reviews([review(head.upper())], head, APPROVERS), set())
        self.assertEqual(pr_gate.binding_reviews([review(head)], head, APPROVERS, AUTHOR), {"maint"})

    def test_missing_data_fails_closed(self):
        head = self.doc_change("no data\n")
        for kw in ({"reviews": None, "state": "same"}, {"reviews": [review(head)], "state": None}):
            with self.subTest(kw=list(kw)):
                res = self.gate(head, **kw)
                self.assertFalse(res["pass"])
                self.assertTrue(any("fails closed" in p for p in res["problems"]), res)
        self.assertIsNone(pr_gate.parse_reviews('{"id": 1}\n'))
        for bad in ({"id": "1"}, {"id": True}, {"user_id": "101"}, {"state": None}, {"submitted_at": 5}):
            with self.subTest(bad=bad):
                self.assertIsNone(pr_gate.parse_reviews(json.dumps({**review(head), **bad})))
        self.assertEqual(len(pr_gate.parse_reviews("\n".join(json.dumps(review(head)) for _ in range(250)))), 250)

    def test_no_approvers_fails_closed(self):
        head = self.doc_change("no approvers\n")
        res = self.gate(head, reviews=[review(head)], approvers={"ids": {}, "self_confirmation": True})
        self.assertFalse(res["pass"])
        self.assertTrue(any("fails closed" in p for p in res["problems"]), res)
        self.assertEqual(pr_gate.load_approvers(self.repo / "missing.yml"), {"ids": {}, "self_confirmation": False})
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.yml"
            f.write_text("self_confirmation: yes-ish\napprovers:\n  - login: noid\n  - id: '5'\n  - id: 7\n",
                         encoding="utf-8")
            self.assertEqual(pr_gate.load_approvers(f), {"ids": {7: "7"}, "self_confirmation": False})

    def test_trusted_list_matches_accounts(self):
        a = pr_gate.load_approvers()
        self.assertEqual(a["ids"].get(2828689), "haudiobe")

    def test_non_consequential_change_needs_no_review(self):
        head = self.commit(lambda r: (r / "README.md").write_text("x\n", encoding="utf-8"))
        self.assertTrue(self.gate(head, labels=(), state=None)["pass"])

    def test_approver_list_in_the_pull_request_cannot_authorize_it(self):
        def mutate(r):
            (r / ".github").mkdir(exist_ok=True)
            (r / ".github/approvers.yml").write_text("self_confirmation: true\napprovers:\n  - id: 666\n",
                                                     encoding="utf-8")
            (r / "docs/x.md").write_text("self-approved\n", encoding="utf-8")
        head = self.commit(mutate)
        self.assertNotIn(666, pr_gate.load_approvers()["ids"])  # the list next to the tool (trusted base in CI)
        res = pr_gate.check(self.repo, self.base, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL],
                            [review(head, user_id=666, login="attacker")], None, live(head))
        self.assertFalse(res["pass"], res)
        self.assertTrue(any("automation" in c["change"] for c in res["consequential"]), res)

    def test_cli_reads_reviews_and_state_from_environment(self):
        head = self.doc_change("cli\n")
        with tempfile.TemporaryDirectory() as t:
            ev, rv, lv = Path(t) / "event.json", Path(t) / "reviews.jsonl", Path(t) / "live.json"
            ev.write_text(json.dumps({"pull_request": {"body": GOOD_BODY, "labels": [{"name": pr_gate.CONFIRM_LABEL}],
                                                       "base": {"sha": self.base}, "head": {"sha": head}}}),
                          encoding="utf-8")
            uid = sorted(pr_gate.load_approvers()["ids"])[0]
            good = json.dumps(review(head, user_id=uid, login="x")) + "\n"
            incomplete = json.dumps({k: v for k, v in review(head, user_id=uid).items() if k != "editor"})
            ok_live = json.dumps(live(head))
            cmd = [sys.executable, "-I", str(TOOLS / "pr_gate.py"), "--root", str(self.repo), "--event", str(ev)]
            for lines, state, code in (("", ok_live, 1), ("not json\n", ok_live, 1), (good + incomplete + "\n", ok_live, 1),
                                       (good + "[1]\n", ok_live, 1), (good, "not json", 1),
                                       (good, json.dumps(live(head, labels=())), 1),
                                       (good, json.dumps({**live(head), "author_id": "1"}), 1),
                                       (good, json.dumps(live(self.base)), 1),
                                       (good, ok_live, 0)):
                rv.write_text(lines, encoding="utf-8")
                lv.write_text(state, encoding="utf-8")
                env = {**os.environ, "PR_GATE_REVIEWS": str(rv), "PR_GATE_LIVE": str(lv)}
                with self.subTest(lines=lines[:20], state=state[:40]):
                    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
                    self.assertEqual(r.returncode, code, r.stdout + r.stderr)

class GeneratedViews(unittest.TestCase):
    """Every path the gate treats as generated is written by a generator and verified by its --check in the
    required CI job: a hand edit to it fails CI, so leaving it out of the procedure classification is safe."""

    def test_each_generated_path_has_a_marker_and_a_required_check(self):
        ci = (ROOT / ".github/workflows/reusable-checks.yml").read_text(encoding="utf-8")
        self.assertEqual(set(pr_gate.GENERATED), set(pr_gate.GENERATED_BY))
        for path, tool in pr_gate.GENERATED_BY.items():
            with self.subTest(path=path):
                self.assertIn(f"python -I tools/{tool} --check", ci)
                if path.endswith(".md"):
                    head = (ROOT / path).read_text(encoding="utf-8")[:600]
                    self.assertRegex(head, rf"(GENERATED by |Generated [0-9-]+ by `)tools/{re.escape(tool)}")
                elif path.startswith("docs/"):
                    for f in sorted((ROOT / path).glob("*.md")):
                        self.assertRegex(f.read_text(encoding="utf-8")[:600], rf"(GENERATED by |Generated [0-9-]+ by `)tools/{re.escape(tool)}",
                                         f.name)

    def test_partly_generated_dashboard_page_is_not_in_the_set(self):
        self.assertFalse("docs/dashboard.md".startswith(pr_gate.GENERATED))


class FakeGh:
    def __init__(self):
        self.labels, self.milestones, self.issues, self.calls = [], [], [], []

    def get_all(self, path):
        return {"labels": self.labels, "milestones": self.milestones, "issues": self.issues}[path.split("?")[0]]

    def post(self, path, payload, method="POST"):
        self.calls.append((method, path))
        if path == "labels":
            self.labels.append(dict(payload))
        elif path == "milestones":
            self.milestones.append(dict(payload))
        elif path == "issues":
            self.issues.append({"title": payload["title"], "body": payload["body"]})
        elif path.startswith("labels/"):
            lab = next(x for x in self.labels if x["name"] == urllib.parse.unquote(path[7:]))
            lab.update(color=payload["color"], description=payload["description"])
        return {}


class Bootstrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = bg.build_plan(ROOT, TODAY)

    def test_plan_has_no_duplicates(self):
        names = [x["name"] for x in self.plan["labels"]]
        self.assertEqual(len(names), len(set(names)))
        keys = [x["key"] for x in self.plan["issues"]]
        self.assertEqual(len(keys), len(set(keys)))

    def test_idempotent(self):
        gh = FakeGh()
        first = bg.apply(bg.diff(self.plan, gh), gh, with_issues=True)
        self.assertTrue(first)
        self.assertEqual(bg.diff(self.plan, gh), [])
        self.assertEqual(bg.apply(bg.diff(self.plan, gh), gh, with_issues=True), [])

    def test_issues_only_with_flag(self):
        gh = FakeGh()
        bg.apply(bg.diff(self.plan, gh), gh, with_issues=False)
        self.assertEqual(gh.issues, [])

    def test_never_deletes(self):
        gh = FakeGh()
        gh.labels.append({"name": "unrelated", "color": "000000", "description": ""})
        bg.apply(bg.diff(self.plan, gh), gh, with_issues=True)
        self.assertNotIn("DELETE", {m for m, _ in gh.calls})
        self.assertIn("unrelated", [x["name"] for x in gh.labels])

    def test_apply_refused_without_confirmation(self):
        self.assertEqual(bg.main(["--apply", "--repo", "o/r", "--today", "2026-12-10"]), 2)
        self.assertEqual(bg.main(["--apply", "--repo", "o/r", "--confirm", "o/r", "--today", "2026-12-10"]), 2)

    def test_scan_finds_restricted_needle(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "r.yaml"
            term = self.plan["labels"][0]["name"]
            p.write_text(yaml.safe_dump({"restricted_" + "record_version": 1, "normative_identifiers": [],
                                         "restricted_terms": [term], "entries": [], "withheld_fields": []}), encoding="utf-8")
            self.assertTrue(bg.scan_plan(self.plan, p))


# ------------------------------------------------------------------ deadlines, dependencies, monitor

class Deadlines(unittest.TestCase):
    def test_overdue_and_due(self):
        e = entry("MPEG_media")
        e["lifecycle"].update(incorporated_meeting=154, checklist={}, grandfathered=None)
        st = {d["id"]: d["status"] for d in deadlines.entry_deadlines(e, MS, 156, TODAY)}
        self.assertIn("overdue", st.values())
        e["lifecycle"]["incorporated_meeting"] = 155
        st = {d["id"]: d["status"] for d in deadlines.entry_deadlines(e, MS, 156, TODAY)}
        self.assertIn("due", st.values())

    def test_current_meeting(self):
        self.assertEqual(deadlines.current_meeting(MS, TODAY), 156)
        self.assertIsNone(deadlines.current_meeting(MS, dt.date(2020, 1, 1)))


class Dependencies(unittest.TestCase):
    def test_register_clean(self):
        self.assertEqual(deps_check.check(REG, MODEL), [])

    def test_cycle_and_unknown(self):
        doc = copy.deepcopy(REG)
        ext = [e for e in doc["extensions"] if e["entry_kind"] == "extension"]
        a, b = ext[0], ext[1]
        a["dependencies"] = [b["identifier"], "MPEG_does_not_exist"]
        b["dependencies"] = [a["identifier"]]
        errs = deps_check.check(doc, MODEL)
        self.assertTrue(any("cycle" in x for x in errs))
        self.assertTrue(any("MPEG_does_not_exist" in x for x in errs))

    def test_order_dependencies_first(self):
        o = deps_check.order(REG)
        for e in REG["extensions"]:
            for d in e.get("dependencies") or []:
                if d in o and e["identifier"] in o and d != e["identifier"]:
                    self.assertLess(o.index(d), o.index(e["identifier"]))


class KhronosMonitor(unittest.TestCase):
    def test_drift_detected(self):
        t = km.targets(REG, MS)
        live = {x["key"]: {"state": "open", "merged": False, "updated_at": None} for x in t}
        leg = next(x for x in t if x["role"] == "legacy" and x["register"].split(" ")[0] != "merged")
        live[leg["key"]] = {"state": "closed", "merged": True, "updated_at": None}
        row = next(r for r in km.drift(REG, MS, live) if r["key"] == leg["key"])
        self.assertIn("merged", row["finding"] or "")

    def test_watch_merged_flags_open_checklist(self):
        reg = copy.deepcopy(REG)  # the prefix is registered; reopen the item in one entry to probe detection
        t = km.targets(reg, MS)
        w = next(x for x in t if x["role"] == "watch")
        e = next(e for e in reg["extensions"] if w["register"] in (e["lifecycle"].get("checklist") or {}))
        e["lifecycle"]["checklist"][w["register"]] = {"done": False, "evidence": None}
        live = {w["key"]: {"state": "closed", "merged": True, "updated_at": None}}
        row = next(r for r in km.drift(reg, MS, live) if r["key"] == w["key"])
        self.assertIsNotNone(row["finding"])

    def test_watch_merged_with_checklist_recorded_is_quiet(self):
        t = km.targets(REG, MS)
        w = next(x for x in t if x["role"] == "watch")
        live = {w["key"]: {"state": "closed", "merged": True, "updated_at": None}}
        row = next(r for r in km.drift(REG, MS, live) if r["key"] == w["key"])
        self.assertIsNone(row["finding"])


# ------------------------------------------------------------------ schema check, traceability

class SchemaCheck(unittest.TestCase):
    def test_only_known_findings(self):
        res = schema_check.split_known(schema_check.check(ROOT), ROOT)
        self.assertEqual(res["errors"], [], res["errors"])


class Traceability(unittest.TestCase):
    def test_all_destinations_resolve(self):
        self.assertEqual(traceability.verify(load("registry/requirements.yaml"), ROOT), [])

    def test_bad_destination_detected(self):
        doc = load("registry/requirements.yaml")
        r = next(x for x in doc["requirements"] if x["migration_status"] == "migrated")
        r["destination"] = ["docs/lifecycle.md#no-such-anchor"]
        r["mechanism"] = ["registry-field:lifecycle.nonexistent", "checklist:nonexistent"]
        self.assertEqual(len(traceability.verify(doc, ROOT)), 3)

    def test_no_silent_drop(self):
        for r in load("registry/requirements.yaml")["requirements"]:
            if r["migration_status"] == "dropped-with-reason" and r.get("public", True):
                self.assertTrue(r.get("change") or r.get("notes"), r["id"])
            self.assertNotEqual(r["migration_status"], "gap", r["id"])

    def test_view_fresh(self):
        doc = load("registry/requirements.yaml")
        self.assertEqual((ROOT / "docs/traceability.md").read_text(encoding="utf-8"), traceability.render(doc))


# ------------------------------------------------------------------ workflow policy

class WorkflowPolicy(unittest.TestCase):
    WF = sorted((ROOT / ".github/workflows").glob("*.yml"))

    def doc(self, p):
        return yaml.safe_load(p.read_text(encoding="utf-8"))

    def test_pipelines_fail_on_any_command(self):
        # The default 'run' shell is 'bash -e' without pipefail: in "tool | tee" only tee's status counts, and a
        # failing check would pass. A step with a pipeline must use 'shell: bash' (bash -eo pipefail) or set it.
        pipe = re.compile(r"(?<![|])\|(?![|])")
        for p in self.WF:
            d = self.doc(p)
            wf_shell = ((d.get("defaults") or {}).get("run") or {}).get("shell")
            for job_id, job in (d.get("jobs") or {}).items():
                job_shell = ((job.get("defaults") or {}).get("run") or {}).get("shell")
                for i, s in enumerate(job.get("steps") or []):
                    run = s.get("run", "")
                    if not pipe.search(run):
                        continue
                    shell = s.get("shell") or job_shell or wf_shell
                    with self.subTest(f"{p.name} {job_id} step {i}"):
                        self.assertTrue(shell == "bash" or "set -o pipefail" in run,
                                        f"pipeline without pipefail: {run.strip()[:80]}")

    def test_top_level_permissions_empty(self):
        for p in self.WF:
            with self.subTest(p.name):
                self.assertEqual(self.doc(p).get("permissions"), {})

    def test_no_pull_request_target_or_workflow_run(self):
        for p in self.WF:
            on = self.doc(p).get(True) or self.doc(p).get("on")
            keys = set(on) if isinstance(on, dict) else set(on if isinstance(on, list) else [on])
            with self.subTest(p.name):
                self.assertFalse(keys & {"pull_request_target", "workflow_run", "issue_comment"}, keys)

    def test_actions_pinned_to_sha(self):
        for p in self.WF:
            for m in re.finditer(r"uses:\s*([^\s#]+)", p.read_text(encoding="utf-8")):
                u = m.group(1)
                if u.startswith("./"):
                    continue
                with self.subTest(p.name, uses=u):
                    self.assertRegex(u, r"@[0-9a-f]{40}$")

    def test_no_event_expressions_in_run(self):
        for p in self.WF:
            for job in (self.doc(p).get("jobs") or {}).values():
                for step in job.get("steps") or []:
                    with self.subTest(p.name, step=step.get("name")):
                        self.assertNotRegex(step.get("run") or "", r"\$\{\{\s*(github\.event|github\.head_ref|inputs\.)")

    def test_checkout_without_credentials(self):
        for p in self.WF:
            for job in (self.doc(p).get("jobs") or {}).values():
                for step in job.get("steps") or []:
                    if "actions/checkout" in str(step.get("uses")):
                        with self.subTest(p.name):
                            self.assertIs((step.get("with") or {}).get("persist-credentials"), False)

    def test_pages_deploy_only_manual_and_environment(self):
        for p in self.WF:
            d = self.doc(p)
            for name, job in (d.get("jobs") or {}).items():
                if any("deploy-pages" in str(s.get("uses")) for s in job.get("steps") or []):
                    with self.subTest(p.name, job=name):
                        self.assertIn("github.event_name == 'workflow_dispatch'", str(job.get("if")))
                        self.assertEqual((job.get("environment") or {}).get("name") if isinstance(job.get("environment"), dict)
                                         else job.get("environment"), "github-pages")
                        self.assertIn("deploy", str(job.get("if")))

    def test_write_permissions_are_job_scoped_and_minimal(self):
        allowed = {"contents": {"read"}, "issues": {"read", "write"}, "pull-requests": {"read", "write"},
                   "pages": {"write"}, "id-token": {"write"}, "actions": {"read"}}
        for p in self.WF:
            for name, job in (self.doc(p).get("jobs") or {}).items():
                for k, v in (job.get("permissions") or {}).items():
                    with self.subTest(p.name, job=name, perm=k):
                        self.assertIn(v, allowed.get(k, set()))


class Demo(unittest.TestCase):
    def test_demo_runs_and_guards_hold(self):
        r = subprocess.run([sys.executable, "-I", str(TOOLS / "lifecycle_demo.py")], capture_output=True, text=True,
                           encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.count("**ALLOWED**"), 3)
        self.assertGreaterEqual(r.stdout.count("**REFUSED**"), 8)


class ReviewRegressions(unittest.TestCase):
    """Probes from the independent review and the security assessment."""

    def test_grandfathering_cannot_waive_later_stage(self):
        e = entry("MPEG_node_avatar")
        later = MODEL.by_id["khronos-submitted"]["requires"]
        e["lifecycle"]["grandfathered"]["items"] = list(later["checklist"]) + list(later["approvals"])
        e["lifecycle"]["blocked"] = None
        ok, why = lifecycle.transition(e, MODEL, "khronos-submitted")
        self.assertFalse(ok)
        self.assertTrue(any("External submission approved" in r for r in why), why)
        self.assertTrue(any("later stage" in x for x in lifecycle.check_entry(e, MODEL)))

    def test_grandfathering_before_stage_bounded(self):
        e = entry("MPEG_node_avatar")
        e["lifecycle"]["grandfathered"]["before_stage"] = "maintained"
        e["lifecycle"]["blocked"] = None
        why = lifecycle.transition(e, MODEL, "khronos-submitted")[1]
        self.assertTrue(any("CLA" in r for r in why), why)
        self.assertTrue(any("before_stage" in x for x in lifecycle.check_entry(e, MODEL)))

    def test_unknown_current_stage_does_not_crash(self):
        e = entry("MPEG_media")
        e["lifecycle"]["stage"] = None
        self.assertFalse(lifecycle.transition(e, MODEL, "published")[0])

    def test_grandfathering_change_is_consequential(self):
        b = {"extensions": [entry("MPEG_media")]}
        h = copy.deepcopy(b)
        h["extensions"][0]["lifecycle"]["grandfathered"]["items"] = []
        _, cons = pr_gate.registry_changes(b, h, MODEL)
        self.assertTrue(any("grandfathering" in c for c, _ in cons))
        h = copy.deepcopy(b)
        h["extensions"][0]["lifecycle"]["approvals"] = []
        _, cons = pr_gate.registry_changes(b, h, MODEL)
        self.assertTrue(any("removed" in c for c, _ in cons))

    def test_seed_issue_not_flagged(self):
        plan = bg.build_plan(ROOT, TODAY)
        i = plan["issues"][0]
        self.assertIsNone(issue_check.check(i["body"], i["labels"], ROOT)["form"])

    def test_bounded_regex_cost(self):
        import time
        form = issue_check.forms(ROOT)["extension-development"]
        t0 = time.time()
        issue_check.check(filled(form) + "\n" * 60000 + "a" * 60000 + "<!--" * 5000, ["form:extension-development"], ROOT)
        pr_gate.section("## Summary\n" + "<!--" * 20000, "Summary")
        self.assertLess(time.time() - t0, 5)

    def test_safe_url_rejects_protocol_relative(self):
        self.assertIn('u.indexOf("//") < 0', dashboard.SITE_JS)

    def test_freshness_check_stable_over_time(self):
        r = subprocess.run([sys.executable, "-I", str(TOOLS / "dashboard.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_requirement_count_change_detected(self):
        doc = load("registry/requirements.yaml")
        doc["requirements"].pop()
        self.assertTrue(traceability.invariants(doc))


class PrGateMergeBase(unittest.TestCase):
    def test_changes_on_main_after_branching_are_not_attributed(self):
        with tempfile.TemporaryDirectory() as t:
            r = Path(t)
            git(r, "init", "-q")
            git(r, "config", "user.email", "test@example.invalid")
            git(r, "config", "user.name", "test")
            (r / "registry").mkdir()
            for p in ("registry/extensions.yaml", "registry/lifecycle.yaml"):
                (r / p).write_bytes((ROOT / p).read_bytes())
            git(r, "add", "-A")
            git(r, "commit", "-qm", "base")
            fork = git(r, "rev-parse", "HEAD")
            d = yaml.safe_load((r / "registry/extensions.yaml").read_text(encoding="utf-8"))
            d["extensions"][0]["lifecycle"]["blocked"] = {"reason_class": "external-dependency", "refs": ["changed on main"]}
            (r / "registry/extensions.yaml").write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8")
            git(r, "commit", "-qam", "main moves on")
            main = git(r, "rev-parse", "HEAD")
            git(r, "checkout", "-q", fork)
            d = yaml.safe_load((r / "registry/extensions.yaml").read_text(encoding="utf-8"))
            d["extensions"][1]["name"] = d["extensions"][1]["name"]  # unrelated rewrite of the file
            d["registry_version"] = d.get("registry_version")
            (r / "registry/extensions.yaml").write_text(yaml.safe_dump(d, sort_keys=False) + "# note\n", encoding="utf-8")
            git(r, "commit", "-qam", "pr")
            head = git(r, "rev-parse", "HEAD")
            res = pr_gate.check(r, main, head, GOOD_BODY, [pr_gate.CONFIRM_LABEL])
            self.assertFalse(any("blocked state" in c["change"] for c in res["consequential"]), res)


class SecondReviewRegressions(unittest.TestCase):
    """Probes from the second independent security review."""

    def base_head(self, mutate, new_id=None):
        b = entry("MPEG_accessor_timed")
        h = copy.deepcopy(b)
        mutate(h["lifecycle"], h)
        if new_id is not None:
            h["id"] = new_id
        return {"extensions": [b]}, {"extensions": [h]}

    def test_new_entry_checked_and_grandfathering_needs_decision(self):
        def m(lc, h):
            lc.update(stage="khronos-hosted", blocked=None, khronos="merged", approvals=[])
            h["registration_status"] = "merged"
            h["community"] = {"pr": 1}
            lc["grandfathered"] = {"before_stage": "maintained", "reason": "x" * 12,
                                   "items": [i for s in MODEL.stages[:7] for k in ("checklist", "approvals")
                                             for i in (MODEL.by_id[s].get("requires") or {}).get(k, [])]}
        b, h = self.base_head(m, new_id=998)
        problems, cons = pr_gate.registry_changes(b, h, MODEL)
        self.assertTrue(any("grandfathered.decision" in p for p in problems), problems)
        self.assertTrue(any("beyond 'proposed'" in c for c, _ in cons))

    def test_renumbering_is_checked_as_new(self):
        def m(lc, h):
            lc.update(stage="khronos-submitted", blocked=None)
        b, h = self.base_head(m, new_id=999)
        problems, _ = pr_gate.registry_changes(b, h, MODEL)
        self.assertTrue(problems)

    def test_base_without_lifecycle_does_not_skip_checks(self):
        b0 = entry("MPEG_node_avatar")
        del b0["lifecycle"]
        h = entry("MPEG_node_avatar")
        h["lifecycle"].update(stage="khronos-submitted", blocked=None)
        problems, _ = pr_gate.registry_changes({"extensions": [b0]}, {"extensions": [h]}, MODEL)
        self.assertTrue(any("not justified" in p for p in problems), problems)

    def test_backward_approval_does_not_count_forward(self):
        e = entry("MPEG_accessor_timed")
        lc = e["lifecycle"]
        lc.update(stage="development", grandfathered=None, blocked=None,
                  approvals=[{"gate": "wg3-stage", "record": "WG 3 N0000 (test)", "for_transition": "tuc"}])
        self.assertIn("wg3-stage", [g[1] for g in lifecycle.missing_for(e, MODEL, "mpeg-approved") if g[0] == "approval"])

    def test_backward_move_needs_fresh_decision(self):
        def m(lc, h):
            lc["approvals"].append({"gate": "wg3-stage", "record": "WG 3 N0000 (test)", "for_transition": "development"})
        b, h = self.base_head(m)
        b["extensions"][0] = copy.deepcopy(h["extensions"][0])  # decision already in the base
        h["extensions"][0]["lifecycle"]["stage"] = "development"
        problems, _ = pr_gate.registry_changes(b, h, MODEL)
        self.assertTrue(any("in this pull request" in p for p in problems), problems)

    def test_placeholder_and_duplicate_records_rejected(self):
        e = entry("MPEG_accessor_timed")
        e["lifecycle"]["approvals"] = [{"gate": "wg3-stage", "record": True}, {"gate": "wg3-stage", "record": "TBD"}]
        errs = lifecycle.check_entry(e, MODEL)
        self.assertTrue(any("no valid record" in x for x in errs))
        self.assertTrue(any("duplicate" in x for x in errs))

    def test_grandfathering_bad_types_fail_closed(self):
        for items in ("publication-gate", {"a": 1}, 5):
            e = entry("MPEG_accessor_timed")
            e["lifecycle"]["grandfathered"]["items"] = items
            self.assertTrue(lifecycle.check_entry(e, MODEL))
        e = entry("MPEG_accessor_timed")
        e["lifecycle"]["grandfathered"] = ["x"]
        self.assertTrue(lifecycle.check_entry(e, MODEL))

    def test_summary_escapes_register_text(self):
        out = pr_gate.summary_md({"pass": False, "files": 1, "notes": [], "consequential": [],
                                  "problems": ["X)\nPR quality gate: PASS\n![x](https://attacker.example/p.png"]})
        self.assertEqual(out.count("\n"), 2)
        self.assertNotIn("![x](", out)

    def test_unknown_base_head_fails_closed(self):
        res = pr_gate.check(ROOT, None, None, GOOD_BODY, [pr_gate.CONFIRM_LABEL])
        self.assertFalse(res["pass"])

    def test_gate_workflow_runs_trusted_code_only(self):
        wf = yaml.safe_load((ROOT / ".github/workflows/pr-quality-gate.yml").read_text(encoding="utf-8"))
        steps = wf["jobs"]["gate"]["steps"]
        self.assertIn("base.sha", str(steps[0]["with"]["ref"]))
        self.assertNotIn("path", steps[0]["with"])
        self.assertEqual(steps[1]["with"]["path"], "pr")
        runs = " ".join(s.get("run", "") for s in steps)
        self.assertIn("python -I tools/pr_gate.py --root pr", runs)
        gate = next(s for s in steps if "pr_gate.py" in s.get("run", ""))
        fetch = next(s for s in steps if "reviews.jsonl" in s.get("run", ""))
        self.assertIn("reviews.jsonl", gate["env"]["PR_GATE_REVIEWS"])
        self.assertIn("pr-live.json", gate["env"]["PR_GATE_LIVE"])
        self.assertIn("pr-live.json", fetch["run"])
        self.assertIn("reviews.jsonl", fetch["run"])
        self.assertEqual(wf["jobs"]["gate"]["permissions"], {"contents": "read", "pull-requests": "read"})
        on = wf.get(True) or wf.get("on")
        self.assertEqual(set(on), {"pull_request", "pull_request_review"})
        self.assertEqual(set(on["pull_request"]["types"]) & {"labeled", "unlabeled", "synchronize"},
                         {"labeled", "unlabeled", "synchronize"})
        self.assertEqual(set(on["pull_request_review"]["types"]), {"submitted", "edited", "dismissed"})
        self.assertIn("graphql --paginate", fetch["run"])
        self.assertIn("pageInfo { hasNextPage endCursor }", fetch["run"])
        self.assertIn("$endCursor", fetch["run"])
        for k in pr_gate.REVIEW_KEYS:
            self.assertIn(f"{k}:", fetch["run"])
        text = (ROOT / ".github/workflows/pr-quality-gate.yml").read_text(encoding="utf-8")
        self.assertNotIn("secrets.", text)
        self.assertNotIn("write", str(wf["jobs"]["gate"]["permissions"]))
        self.assertEqual(wf["jobs"]["gate"]["name"], "PR quality gate", "required status check name")
        self.assertTrue((ROOT / ".github/approvers.yml").exists())
        self.assertTrue(pr_gate.load_approvers(), "the trusted approvers list must not be empty")
        for p in (ROOT / ".github/workflows").glob("*.yml"):
            self.assertNotIn("python -m pip", p.read_text(encoding="utf-8"), p.name)


if __name__ == "__main__":
    unittest.main()


class GrandfatheringPending(unittest.TestCase):
    """A grandfathering record without a WG 3 decision reference justifies the recorded stage only; it never
    counts for a new transition, a readiness claim or a publication statement."""

    def test_recorded_stage_still_consistent(self):
        e = entry("MPEG_node_avatar")
        self.assertEqual(lifecycle.grandfathering_status(e), "pending")
        self.assertEqual([x for x in lifecycle.check_entry(e, MODEL) if "not justified" in x], [])

    def test_pending_blocks_transition_even_with_all_later_evidence(self):
        e = entry("MPEG_node_avatar")
        e["lifecycle"]["blocked"] = None
        ok, why = lifecycle.transition(e, MODEL, "khronos-submitted")
        self.assertFalse(ok)
        self.assertTrue(any("grandfathered.decision" in r for r in why), why)
        self.assertTrue(any("Publication approved" in r for r in why), why)

    def test_decision_reference_restores_the_waiver(self):
        e = entry("MPEG_node_avatar")
        e["lifecycle"]["blocked"] = None
        e["lifecycle"]["grandfathered"]["decision"] = "WG 3 N0000 (test)"
        self.assertEqual(lifecycle.grandfathering_status(e), "decided")
        why = lifecycle.transition(e, MODEL, "khronos-submitted")[1]
        self.assertFalse(any("grandfathered.decision" in r for r in why), why)
        self.assertFalse(any("Publication approved" in r for r in why), why)

    def test_no_entry_claims_ready_while_pending(self):
        for e in REG["extensions"]:
            if lifecycle.grandfathering_status(e) == "pending":
                self.assertNotEqual(lifecycle.readiness(e, MODEL)[0], "ready", e["identifier"])
