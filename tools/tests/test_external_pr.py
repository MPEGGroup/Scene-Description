# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Decisions of tools/external_pr.py (maintainer helper for pull requests from forks). No network access.

The run data reproduce PR #48 (head 9c45c6a), the first external pull request, as GitHub reported it.

    python -I -m unittest discover -s tools/tests -v
"""
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import external_pr as ep  # noqa: E402

HEAD = "9c45c6ad339b670eaecfbb1773d4162b7186137c"
OLD = "0bce08e" + "0" * 33


FORK, BRANCH = "jordijoangimenez/Scene-Description", "fix/5g-mag-xr-links"


def run(i, event, conclusion, created, name=ep.GATE, head=HEAD, status="completed", repo=FORK, branch=BRANCH):
    return {"id": i, "name": name, "event": event, "status": status, "conclusion": conclusion, "head_sha": head,
            "created_at": created, "head_repository": {"full_name": repo}, "head_branch": branch}


def pull(n=48, head=HEAD, repo=FORK, branch=BRANCH, changed=4):
    return {"number": n, "changed_files": changed, "head": {"sha": head, "ref": branch, "repo": {"full_name": repo}}}


# PR #48 after the confirmation: the push-time gate run failed (no confirmation yet), the label run passed after
# approval, the review run is held (not approvable by API); CI passed; an older head's runs are still held.
PR48 = [
    run(49654384896, "pull_request", "failure", "2026-12-15T21:41:29Z"),
    run(49654385005, "pull_request", "success", "2026-12-15T21:41:29Z", name="CI"),
    run(49657939763, "pull_request_review", "action_required", "2026-12-15T21:59:50Z", repo=ep.REPO),  # as GitHub reports it
    run(49657946016, "pull_request", "success", "2026-12-15T21:59:51Z"),
    run(49572329633, "pull_request", "action_required", "2026-12-15T15:10:32Z", head=OLD),
]


class Decisions(unittest.TestCase):
    def test_held_runs_split_by_approvability(self):
        approvable, other = ep.held_runs(PR48, HEAD)
        self.assertEqual([r["id"] for r in approvable], [])
        self.assertEqual([r["id"] for r in other], [49657939763])
        approvable, _ = ep.held_runs(PR48, OLD)
        self.assertEqual([r["id"] for r in approvable], [49572329633])  # only on the head asked for

    def test_latest_gate_run_per_context(self):
        latest = ep.latest_per_context(PR48, HEAD)
        self.assertEqual(latest["pull_request"]["id"], 49657946016)
        self.assertEqual(latest["pull_request_review"]["id"], 49657939763)

    def test_stale_runs(self):
        self.assertEqual(ep.stale_gate_runs(PR48, HEAD), [])  # the label run superseded the push-time failure
        before = [r for r in PR48 if r["id"] != 49657946016]
        self.assertEqual([r["id"] for r in ep.stale_gate_runs(before, HEAD)], [49654384896])
        review_failed = [dict(r, conclusion="failure") if r["id"] == 49657939763 else r for r in PR48]
        self.assertEqual([r["id"] for r in ep.stale_gate_runs(review_failed, HEAD)], [49657939763])
        running = [dict(r, status="in_progress", conclusion=None) if r["id"] == 49654384896 else r for r in before]
        self.assertEqual(ep.stale_gate_runs(running, HEAD), [])

    def test_sensitive_paths(self):
        self.assertEqual(ep.sensitive(["README.md", "docs/ecosystem.md", "registry/repositories.yaml"]), [])
        self.assertEqual(ep.sensitive(["docs/x.md", ".github/workflows/ci.yml", "tools/pr_gate.py"]),
                         [".github/workflows/ci.yml", "tools/pr_gate.py"])

    def test_confirmation_body(self):
        self.assertEqual(ep.confirmation_body("Checked the links."), "Checked the links.\n\nhuman-approval:confirmed\n")
        for bad in ("", "  ", "ok\nhuman-approval:confirmed"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                ep.confirmation_body(bad)

    def test_held_runs_are_matched_by_head_repository_and_branch(self):
        held = ep.held_by_pr(PR48, [pull()])
        self.assertEqual(list(held), [(48, HEAD)])  # the old head's run is not attributed to the PR
        self.assertEqual(ep.held_by_pr(PR48, []), {})
        other = pull(n=99, repo="someone/Scene-Description")  # a second pull request with the same head commit
        held_other = ep.held_by_pr(PR48, [other])
        # review-event runs carry only the branch name; the other fork's approvable runs are never PR #48's
        self.assertEqual([r["event"] for rs in held_other.values() for r in rs], ["pull_request_review"])
        self.assertEqual(ep.held_runs([r for rs in held_other.values() for r in rs], HEAD)[0], [])
        self.assertEqual(list(ep.held_by_pr(PR48, [pull(branch="other")])), [])
        self.assertEqual(sorted(ep.held_by_pr(PR48 + [run(1, "pull_request", "action_required", "z",
                                                          repo="someone/Scene-Description")], [pull(), other])),
                         [(48, HEAD), (99, HEAD)])

    def test_review_runs_report_the_base_repository(self):
        self.assertTrue(ep.same_source(PR48[2], pull()))
        self.assertFalse(ep.same_source(dict(PR48[2], event="pull_request"), pull()))  # only for review events

    def test_file_list_must_be_complete(self):
        self.assertTrue(ep.files_complete(pull(changed=2), ["a", "b"]))
        self.assertFalse(ep.files_complete(pull(changed=3001), ["a"] * 3000))
        self.assertFalse(ep.files_complete(pull(changed=3000), ["a"] * 3000))
        self.assertFalse(ep.files_complete(pull(changed=5), ["a", "b"]))

    def test_one_notice_per_head(self):
        self.assertTrue(ep.needs_notice([], HEAD))
        posted = [{"body": ep.NOTICE.format(sha=HEAD), "user": {"login": ep.BOT}}]
        self.assertFalse(ep.needs_notice(posted, HEAD))
        self.assertTrue(ep.needs_notice(posted, OLD))  # a new head gets its own notice
        self.assertTrue(ep.needs_notice([{"body": "mentions " + HEAD, "user": {"login": ep.BOT}}], HEAD))
        copied = [{"body": ep.NOTICE_MARK.format(sha=HEAD), "user": {"login": "someone"}}]
        self.assertTrue(ep.needs_notice(copied, HEAD))  # anyone can copy the marker: it does not suppress


if __name__ == "__main__":
    unittest.main()
