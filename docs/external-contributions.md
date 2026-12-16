<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# External contributions: from fork to merge

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This page is for anyone who proposes a change from their own fork, in
particular a first pull request. It describes what happens after you open a
pull request, which steps are yours and which belong to a maintainer. It
complements [CONTRIBUTING.md](../CONTRIBUTING.md) and
[automation.md](automation.md#human-gates).

## 1 Before you start

- For anything beyond a small correction, open an issue first (forms under
  "New issue"). Corrections of links and typos can go straight to a pull
  request.
- Fork the repository, create a branch, and keep one topic per pull request.
- Optional, but it saves a round trip: run the checks locally
  ([local-validation.md](local-validation.md)).

## 2 Open the pull request

Fill in the template:

- **Summary**: what changes and why, with sources for factual statements.
- **MPEG basis**: a WG 3 document, an m-number, or `editorial` for links,
  typos and descriptions of external material.
- **Checklist**: tick the publication confirmation. Nothing in the pull
  request may come from unpublished amendments or working drafts.

Leave "Allow edits by maintainers" ticked. A maintainer can then update the
branch with `main` for you if that is the only thing missing. GitHub does not
offer this option for forks owned by an organisation; then you update the
branch yourself.

## 3 What happens after you open the pull request

**Your first pull request: checks wait for a maintainer.** GitHub does not
run workflows on a pull request from a first-time contributor's fork until a
maintainer approves them. The repository uses GitHub's policy for
first-time contributors. Until then the pull request shows *workflows
awaiting approval*, or no checks at all. You don't need to do anything. A
maintainer reads the changed files first and then approves the runs.

The hold applies again to each new push, and to the check that runs when
you edit the description, until your first pull request is merged. After that, checks on your pull requests start by themselves.

**Two required checks.**

| Check | What it checks | If it fails |
| --- | --- | --- |
| `checks / Register, lifecycle, schemas, publication, licence metadata, generated views` (CI) | the same checks as [local validation](local-validation.md) | yours to fix; the log names the file |
| `PR quality gate` | the description; lifecycle transitions; whether a maintainer must confirm the change | description problems are yours to fix. "consequential changes need the label" or "confirmation is not bound to the head commit" means the change waits for a maintainer, as expected |

The gate's summary names the class of the change:

- **none**: nothing to confirm.
- **editorial**: only external link targets, spelling, or descriptions on
  the informative pages, as the gate finds in the diff. A maintainer reviews
  and confirms the change.
- **consequential**: procedures, the lifecycle model, register approvals,
  forms, workflows or tools. Confirmed by the role the summary names; for
  procedure changes that is WG 3, via the BoG chair.

**Review.** A maintainer may ask for changes in review comments. Every
conversation must be resolved before merge.

**Keeping the branch up to date.** `main` accepts only pull requests that
are up to date with it. If `main` moved on, use "Update branch" or merge
`main` into your branch. Do not rebase or force-push a branch that is
already under review. Every push creates a new head commit, so the
maintainer confirms it again. On a first pull request, a push also holds the
checks again until a maintainer approves them.

**Merge, deployment, closing the issue.** A maintainer merges. If the pull
request says `Closes #<issue>`, the issue closes at the merge. The public
site is redeployed in a separate, approved step, so a merged change appears
on the site at the next deployment.

## 4 Who does what

| Step | Contributor | Maintainer |
| --- | --- | --- |
| Issue (if needed), fork, branch, change | ✓ | |
| Local checks (optional) | ✓ | |
| Pull request with a complete description | ✓ | |
| Approve workflow runs of a first-time contributor, after reading the diff | | ✓ |
| Fix CI failures and description problems | ✓ | |
| Review; request changes or confirm | | ✓ |
| Answer review comments; push fixes | ✓ | |
| Update the branch with `main` when asked | ✓ (or the maintainer, if edits are allowed) | |
| Confirm the exact head (label and review with `human-approval:confirmed`) | | ✓ |
| Re-run stale gate runs after the confirmation | | ✓ |
| Merge (never with an administrator bypass) | | ✓ |
| Deploy the site; thank the contributor; check that the issue closed | | ✓ |

## 5 For maintainers: processing an external pull request

### Being notified of held runs

GitHub shows held runs only on the pull request and sends no notification of
its own. The workflow `external-pr-notice.yml` closes that gap. Every hour,
from `main`, it posts one fixed comment on each open pull request whose
current head has runs awaiting approval:
- at most one notice per head (only the bot's own earlier notice counts);
- at most 5 notices per run;
- its permissions are `contents: read`, `actions: read` and
  `pull-requests: write`;
- it runs no pull request code.

The comment reaches maintainers only through their subscription. Each
maintainer:

1. **Watches the repository** (Watch → *All Activity*). With *All
   Activity*, `gh api repos/MPEGGroup/Scene-Description/subscription`
   shows `"subscribed": true`. *Custom* → *Pull requests* also delivers
   the comment, but the API does not report it as `subscribed`.
2. **Receives the notifications.** In GitHub's notification settings,
   *Watching* is delivered on GitHub, by e-mail, or both.

`python -I tools/external_pr.py held` lists the same pull requests on demand.
GitHub disables scheduled workflows of a public repository after 60 days
without activity. If the notice stops, re-enable it under Actions →
*External PR notice*. If a notice cannot be posted (for example on a
locked conversation), the run fails and is retried every hour until the
pull request is handled.

### Steps

The helper `tools/external_pr.py` uses your own GitHub CLI credentials and
does steps 1, 3 and 4 below for the head you name. It stops if the pull
request has moved on, and it never merges:
`status <n>`; `approve-runs <n> --head <sha>`;
`confirm <n> --head <sha> --message "<what you checked>"`;
`rerun-stale <n> --head <sha>`. The manual commands are given with each
step.

1. **Read the diff before approving runs.** Approving runs code from the
   fork in CI. The workflows have read-only tokens and no secrets, but they
   do run the fork's code. Changes to `.github/` or `tools/` need a security
   review first (limitation C in
   [automation.md](automation.md#temporary-limitations-single-maintainer-configuration)).
   Then approve the held runs: "Approve and run" on the pull request, or
   `gh api -X POST repos/MPEGGroup/Scene-Description/actions/runs/<id>/approve`.
   Only `pull_request` runs can be approved through the API. A held
   `pull_request_review` run cannot, and it does not block the merge.
2. **Review.** Check the change and its sources.
3. **Confirm the exact head** if the gate asks for a confirmation (class
   editorial or consequential). Post a review on the full head SHA (with
   `commit_id` when using the API) that contains the line
   `human-approval:confirmed`, then add the label. On a first-time
   contributor's pull request, the label and the review start new gate runs,
   and the `pull_request` run is held again: approve it.
4. **Re-run stale gate runs.** The gate keeps one result per event context.
   A run that started before the confirmation was complete stays red until
   it is re-run (`gh run rerun <id>`); see
   [automation.md](automation.md#human-gates).
5. **Merge on the confirmed head**:
   `gh pr merge <n> --merge --match-head-commit <sha>`. Never use `--admin`.
6. **Afterwards**: thank the contributor, check that the referenced issue
   closed, and include the change in the next site deployment
   ([automation.md](automation.md#deployment)).

PR #48 (5G-MAG link corrections, December 2026) was the first external pull
request processed this way.
