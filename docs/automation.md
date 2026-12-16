<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Automation

Status: the MPEG-I Scene Description ad hoc group agreed on 14 December 2026
to deploy the contributor environment, including these workflows and the
GitHub Pages site. The procedures the workflows support (lifecycle, review
gates, approval labels) are proposals to ISO/IEC JTC 1/SC 29/WG 3 and are not
yet adopted. The repository settings below are made by the MPEGGroup
administrators as part of the deployment; [Deployment](#deployment) records
how.

Back to [operations](operations.md).

## Workflows

| Workflow | Trigger | Permissions | What it does | Writes |
| --- | --- | --- | --- | --- |
| `ci.yml` → `reusable-checks.yml` | pull request, push to main, manual | `contents: read` | unit tests; registry validation; lifecycle consistency; dependency checks; schema and example validation; publication eligibility (public rules); licence metadata and format of the files of the change; freshness of status pages, dashboard, traceability and the extension-owner view (`tools/contributors.py`) | nothing |
| `pr-quality-gate.yml` | pull request (opened, edited, synchronised, reopened, labelled, unlabelled); pull request review (submitted, edited, dismissed) | `contents: read`, `pull-requests: read` | description, lifecycle transitions, consequential changes, `human-approval:confirmed` label and its binding to the head commit (review by a listed approver) | nothing |
| `external-pr-notice.yml` | hourly, manual (never on a pull request event) | `contents: read`, `actions: read`, `pull-requests: write` | lists workflow runs that wait for a maintainer's approval on the head of an open pull request (first-time contributors' forks) and posts one notice per held head (fixed text; the head SHA only in a hidden marker) (`tools/external_pr.py notify`) | one fixed comment |
| `issue-completeness.yml` | issue opened, edited, reopened | job 1 `contents: read`; job 2 `issues: write` | checks the issue against its form; adds or removes `needs-info` | one fixed label |
| `dashboard.yml` | push to main (register or generator), manual | build `contents: read`; deploy `pages: write`, `id-token: write` | builds the dashboard artifact; deploys to GitHub Pages only on a manual run with `deploy: true` after environment approval | Pages (gated) |
| `khronos-monitor.yml` → `reusable-report.yml` | weekdays, manual | `contents: read` | reads public pull-request states; reports drift from the register | artifact |
| `milestones-deadlines.yml` → `reusable-report.yml` | weekly, manual | `contents: read` | meeting milestones, delivery and external deadlines | artifact |
| `weekly-report.yml` → `reusable-report.yml` | weekly, manual | `contents: read` | weekly operational report | artifact |
| `package-validation.yml` | manual | `contents: read` | validates a glTF-Community staging branch | artifact |

No workflow publishes an extension, opens or comments on a Khronos pull
request, changes the register, records an approval or merges anything.

Maintainers process pull requests from forks with `tools/external_pr.py`
(`held`, `status`, `approve-runs`, `confirm`, `rerun-stale`). It uses their
own GitHub CLI credentials, names the checked head commit in every write,
refuses to approve runs of a change to `.github/`, `tools/`, `REUSE.toml`
or `LICENSES/` without `--allow-sensitive`, and never merges. See
[external-contributions.md](external-contributions.md#5-for-maintainers-processing-an-external-pull-request).

Generated views (`docs/status/`, `site/`, `docs/traceability.md`,
`docs/contributors.md`, `docs/extensions/`, `docs/gaps.md`,
`docs/implementations.md`, `docs/khronos-status.md`, `docs/repositories.md`)
are whole files written by a generator from the register and verified by
its `--check` in the required CI job. The PR quality gate does not count
them as procedure pages; a change to their generator or to the register
rules is classified on its own. `docs/dashboard.md` is only partly
generated and remains a procedure page.

## Human gates

A consequential change is confirmed in two parts, both checked by the PR
quality gate:

1. the label `human-approval:confirmed`, as read from the API when the gate
   runs (a re-run of an older run does not bring back a removed label); and
2. a pull request review on the full head commit SHA under test, by an
   approver listed in `.github/approvers.yml`, containing the line
   `human-approval:confirmed` (not in a code block, indented code or an HTML
   comment).

Rules of the confirming review:
- **Identity.** Approvers are matched by GitHub account id, not login. The
  gate reads the approver list from the trusted base commit, never from the
  pull request.
- **Latest review only.** Only the approver's latest submitted review counts.
  Any later review by the same approver supersedes the confirmation: a
  changes request, a plain comment, or a review that was dismissed.
- **Edits.** A review edited by anyone other than its author does not count.
- **Pushes.** A push after the review needs a new review on the new head
  commit, so the confirmation is bound to the reviewed revision.
- **Own pull requests.** An approver can confirm their own pull request only
  while `self_confirmation: true` is set in the trusted list. This is a
  temporary setting while there is a single approver.
- **Missing data.** Missing or incomplete review or pull-request data fails
  the gate.
- **CLI and API confirmations** must name the reviewed commit
  (`commit_id`); otherwise GitHub records the head at submission time.
- **Adding an approver** is an automation change and is itself confirmed in
  this way.

### Editorial changes

A change of procedure pages (`docs/`, `CONTRIBUTING.md`, `PROCEDURES.md`) is
in the **editorial class** only if the gate itself finds this in the diff;
what the description says does not count. Every changed line must be edited
in place (no added or removed lines, at most 10 lines per file), in an
existing Markdown file, and change nothing but:

- the target of an external link: `http` or `https`, plain URL characters
  only, and not a GitHub address of the MPEG or Khronos organisations (or
  their sites);
- spelling, word for word: one letter, or one swap of two neighbouring
  letters, per word, in words of three or more letters, with no digits; or
- on the informative pages `docs/ecosystem.md` and `docs/liaison-history.md`
  only, the wording of link text and descriptions (at most 32 changed words and
  punctuation marks per line, removed and added together; numbers such as
  release dates may change).

These keep the strict class:
- a protected word on either side of a change, also as part of a hyphenated
  word or a contraction (*non-binding*, *isn't*);
- a non-ASCII character in a changed word, which also rules out look-alike
  letters;
- a markup character (`` < > ` * _ ~ | \ [ ] ! # = ``), also `_` inside a
  word;
- a change of indentation or of spacing, also at the end of a line;
- a control or line-separator character anywhere in the diff of the page;
- more than 20 changed pages;
- a line longer than 2,000 characters.

The protected list is in `tools/pr_gate.py` (`PROTECTED`). It covers:
- normative and modal words (*must, shall, may, not, only* and others);
- words that invert or quantify (*valid, include, increase, more, first*,
  number words);
- approval, decision, stage, status, publication, licensing and role
  vocabulary;
- identity, quantity and status words with one-letter neighbours (*same,
  some, adopt, vote, official, endorsed* and others);
- extension identifiers (any word with `_`) and document numbers written as
  one word (*n12345*, *m12345*).

The list cannot catch every one-letter change that alters the meaning:
that is why the classification is preliminary (below).

Issue forms, `registry/` files, workflows and tools are never editorial. A
pull request that mixes editorial and other changes keeps the strict class
of the other changes. A changed link target is not checked for what the new
page says: the reviewer opens it.

**The classification is preliminary.** It is computed automatically from the
text of the diff and does not establish that the meaning is unchanged. The
reviewing maintainer reads every editorial change, opens every changed link
target, and escalates any potentially consequential change: they treat it as
strict, ask for WG 3 handling via the BoG chair, and say so in the pull
request. The gate summary repeats this note for every editorial change.
Stricter handling is never lowered by the editorial class. Mixed changes,
normative content, approval records and publication eligibility in the
register (checked separately, above), and security controls (workflows,
tools, the approver list) keep their own class.

Editorial changes still need the label and the exact-head confirmation by an
approver, as above. The difference is the role the summary names: a
maintainer's review (register maintainer) replaces a WG 3 decision via the
BoG chair. The gate does not tie approvers to roles: any listed approver
confirms either class. The gate reports the class (`editorial`,
`consequential` or `none`) in its summary. Changes to the rule or to the
list of informative pages are automation changes.

### Runs of the gate per pull request

The gate runs for each pull-request event (push, label, description) and
for each review event. GitHub keeps one result per event context.
Observed on this repository (PRs #42 to #49, December 2026): a red run of
one context kept the pull request blocked while the other context was
green. Branch protection therefore needs the latest run of **both** contexts
to pass on the head commit. A run from before the confirmation was complete
stays red until it is re-run; it fails closed. Each run reads the labels,
head and reviews when it starts, so a re-run gives the current result.
`concurrency` groups runs by pull request **and** event. A review event no
longer cancels a label-event run (a cancelled run also blocks). A later run
of the same event still replaces an earlier one. If a review-event run
passes on state that a later label removal changes, the label-event run of
that removal fails, and the pull request stays blocked.

### Temporary limitations (single-maintainer configuration)

Two limitations are accepted only while the repository has a single
maintainer who reviews pull requests (decision of 2026-12-15):

| Limitation | Why it remains | Closed when |
| --- | --- | --- |
| **C.** A pull request can rewrite the gate workflow itself, because GitHub runs the workflow of the pull request | Only a review by someone other than the author can catch it | (1) a second qualified reviewer has agreed and has write access; (2) `.github/CODEOWNERS` names the reviewers for `.github/` and `tools/`; (3) the `main` ruleset requires one approving review, code-owner review, dismissal of stale approvals and approval of the most recent push. All three are verified on the live settings |
| **D.** The single approver can confirm their own pull request (`self_confirmation: true` in `.github/approvers.yml`) | With one approver, no consequential change could otherwise be merged | The second approver is listed in `.github/approvers.yml` by account id and `self_confirmation` is set to `false`, in the same pull request that adds `CODEOWNERS` (condition C) |

Until then, the confirmation records which maintainer took responsibility for
the reviewed revision; it is not an independent second review.

| Consequential action | Human gate |
| --- | --- |
| Stage change in the register | Pull request; quality gate re-checks the transition; maintainer sets `human-approval:confirmed` after checking the approval records; CODEOWNERS review by register maintainers |
| New approval record, changed grandfathering or checklist evidence | Same. By procedure, the label is set only after the role named for the gate (`registry/lifecycle.yaml`) has confirmed the record; GitHub cannot enforce who sets a label; the gate enforces that the confirming review comes from a listed approver and is on the head commit, and the CODEOWNERS review completes the control |
| Change of publication eligibility | Same, plus the local publication check with the restricted record |
| Procedure, lifecycle model, schema or form change | WG 3 decision first; BoG chair sets the label |
| External submission (Khronos) | [Submission gate](submission-approval-gate.md); performed by the official WG 3 identity, never by a workflow |
| GitHub Pages deployment | Manual run with `deploy: true` and approval of the `github-pages` environment |
| Labels, milestones, seed issues, project board | `tools/bootstrap_github.py --apply --confirm <repo>` by an administrator; never a workflow |

## Repository settings for the deployment

These are made by the MPEGGroup administrators, not by a workflow or a pull
request. They are **prerequisites for enabling the workflows**: the assurance
of the PR quality gate depends on them.

- before the environment is merged: GitHub Pages source set to "GitHub Actions"
  (a branch-based Pages build from `/docs` would publish `docs/` without
  approval), and Actions disabled until the settings below are in place, or
  the immediate start of the workflows accepted explicitly;
- trusted-base bootstrap of the PR quality gate: the gate runs its tools from
  the base commit (see [Security](#security)), so on the pull request that
  introduces `tools/` it fails closed ("tools/requirements.txt not found").
  This is expected and is not worked around. How that first pull request is
  merged, and how the gate is then confirmed to run on the next pull request,
  is part of the deployment decision and is recorded with it. The gate, its
  base-commit checkout and its fail-closed behaviour are not changed for the
  bootstrap;
- default workflow token permission "read"; GitHub Actions not allowed to
  create or approve pull requests;

- branch protection on `main`: pull request required, CI and PR quality gate
  required, one approving review, CODEOWNERS review required; dismiss stale
  approvals and require approval of the most recent push (the
  `human-approval:confirmed` label stays on a pull request after new pushes, so
  the review of the last push is what binds it);
  **current state (2026-12-15):** repository ruleset 29573958 requires a pull
  request, both checks (strict) and resolved review threads, with no bypass,
  but 0 approving reviews and no CODEOWNERS review. This is a temporary
  configuration while there is a single reviewer; there is no `CODEOWNERS`
  file yet;
- `CODEOWNERS`: `registry/` and `docs/` → register maintainers team;
  `.github/` and `tools/` → maintainers team (team names to be created by the
  MPEGGroup owners);
- `github-pages` environment: required reviewers = gate approvers, deployment
  branch `main` only;
- Actions: "Read repository contents" as default token permission; actions
  restricted to GitHub-owned actions pinned by commit; fork pull request
  workflows require approval for first-time contributors.

## Deployment

The public site is built from `main` by `dashboard.yml` and published only by
a manual run with `deploy: true`, after a required reviewer approves the
`github-pages` environment. The build renders every Markdown page of the
repository with `tools/preview.py --publish` (the same renderer as the local
preview), adds the interactive dashboard (`site/`) and runs the publication
check on the result. Links to folders and to files under `.github/`, which a
static host does not serve, point to the deployed commit on GitHub. The site
header names the deployed commit.

- Eligibility: deploying the site is informational publication of public
  register data. It is separate from the eligibility of an extension for
  publication or Khronos submission, which needs the publication and
  submission gates. A stage justified only by a grandfathering record
  without a WG 3 decision reference is shown as such, and
  `tools/lifecycle.py` never counts it for a new transition or a readiness
  claim.
- Address: the default GitHub Pages address of this repository. Whether the
  environment is also offered at mpeg-sd.org is open.
- Rollback: re-run the deploy job of an earlier successful run (its artifact
  is kept for 90 days), or revert the change on `main` and run the workflow
  again. To take the site down, disable GitHub Pages in the repository
  settings.
- Quality-gate bootstrap: the pull request that introduces `tools/` cannot
  pass the PR quality gate, because the gate runs its tools from the base
  commit, which does not have them yet. That pull request is merged once by an
  administrator as a recorded exception. The record states the decision
  reference and the CI and local gate results attached to the pull request.
  The gate itself is not changed. The next pull request must show the gate
  running from the new base and passing before branch protection is
  completed.

## Security

- Least privilege: every workflow starts from `permissions: {}`; each job asks
  only for what it needs; only three jobs have any write permission (one fixed
  label; one fixed notice per held pull-request head, from a scheduled job
  that runs no pull-request code; Pages deployment behind an environment).
- Safe triggers: `pull_request` (and `pull_request_review` for the quality
  gate, which runs with the same read-only token for forks), never
  `pull_request_target` or `workflow_run`; no secrets are used.
- Untrusted input (issue and pull-request text) is read from the event file by
  the Python tools and never interpolated into shell commands; outputs list
  form labels and rule names, never the submitted text.
- Pinned dependencies: actions are pinned by commit SHA (with the version in a
  comment); Python packages are pinned by version in `tools/requirements.txt`.
  Hash pinning of Python packages is a recommended follow-up.
- The PR quality gate runs from a checkout of the base commit: the gate tool,
  its Python dependencies and the lifecycle model come from there, and the pull
  request is checked out into a subdirectory and read only as data. The
  register is compared from the merge base. The gate fails closed when base or
  head are unknown or git cannot compare them. Limits: GitHub runs the pull
  request's own copy of the workflow file, and a branch from an old base is
  compared from that base, so CODEOWNERS review of `.github/` and `tools/` and
  "require branches to be up to date" are required for the gate's guarantee.
- Register text written into job summaries is reduced to one line with
  Markdown characters escaped.
- Issue and pull-request text is length-capped and scanned with bounded
  patterns; an internal error of the issue check exits with its own code and
  never labels an issue.
- `package-validation.yml` (manual) can run the pre-commit hooks of the
  repository it validates; run it only against KhronosGroup/glTF-Community or
  the official fork. It has a read-only token and no secrets.
- `persist-credentials: false` on every checkout; timeouts and concurrency
  limits on every job.
- The restricted record is never available to CI; the publication scan with the
  restricted record runs locally.

## Testing

- Unit tests (`tools/tests/`) cover the lifecycle engine, dashboard publication
  safety, issue and pull-request checks, the bootstrap tool (with a fake GitHub
  client), deadlines, dependencies, the Khronos monitor (with a snapshot) and the
  workflow policy (pins, permissions, triggers, no expression injection).
- Static analysis: `actionlint` and `zizmor` (auditor persona).
- The workflow steps were executed locally in an isolated clone against the
  committed tree, including the event-driven tools with sample event payloads.
