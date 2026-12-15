<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# External submission and publication approval gate

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This gate applies to every action that leaves the WG 3 working environment:

- a pull request, issue or comment in a Khronos repository
- a push to any public repository, including this one
- acceptance of the Khronos Community Hosting CLA
- any message to a coordinator, Khronos maintainer or liaison

Nothing passes the gate implicitly. Preparing a branch, a draft or a validation report is not approval.

## 1 Who approves

| Action | Approver | Recorded in |
|---|---|---|
| Accept the CLA for the Submitter entity | Authorised representative named by the WG 3 convenor (N1891: "the leadership of WG 03") | Approval record (section 4), with the entity and the CLA version |
| Open a glTF-Community pull request (prefix, Edition 1, each Edition 2 package, update PRs) | Authorised representative, after WG 3 leadership approval of the package | Approval record |
| Push to a public MPEG repository | WG 3 leadership, or the BoG chair under a recorded delegation | Approval record |
| Send coordinator or liaison communications | BoG chair (coordinators); WG 3 convenor (liaison and Khronos naming exceptions) | Approval record, with the final text |

## 2 Evidence required before approval

1. **Validation.** A report from `tools/mpeg_ext_validate.py` for the exact commit to be submitted, run with `--base <upstream base>`, `--registry`, `--source-manifest`, `--changes`, `--run-precommit` and `--run-reuse`. Record the validator commit, the registry hash and the counts. Every FAIL needs a recorded decision.
2. **Independent review.** A review of the package by someone other than its preparer, recorded with name, role and date. A tool-based review counts as preparation, not as this review.
3. **Normative traceability.** The registry entry links identifier → ISO clause/table → source commit → staged commit → validation report. No `decisions_pending` may remain open.
4. **Licensing.** The ISO/IEC notice, licence identifiers and any added text (licence, IP status and trademark sections) must be approved by WG 3. N1891 approves retaining the applicable ISO/IEC notice; any new notice text needs its own approval.
5. **AI assistance.** Where AI tools were used, the PR description carries the AI-assistance statement and the commits carry `Co-Authored-By` / `AI-Model` / `AI-Session` trailers (glTF-Community PROVENANCE.md). The submitter gives the CONTRIBUTING "AI-Assisted Contributions" representation personally; it is never delegated to a tool.
6. **Publication check.** Every item in section 3 is checked.

## 3 Publication check (public history, not only the final tree)

The check covers **every commit that would become public**, not only the final tree. Local preparation branches may contain material that must not be published (members-only document text, withdrawn proposals, internal identifiers, personal addresses). They are therefore never pushed. Instead, a **submission branch** is built:

```sh
git switch -c <submission-branch> <upstream base>
git restore --source=<prepared commit> --staged --worktree -- .
git -c user.name="<submitting identity>" -c user.email="<id>+<account>@users.noreply.github.com" commit -F <public message>
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse <prepared commit>^{tree})"
```

Tree identity carries all validation evidence over to the submission commit. The preparation branch is kept unchanged as the record; history is never rewritten or force-pushed.

Check before pushing:

- [ ] No ISO/IEC text beyond what is already public (published standards, legacy KhronosGroup/glTF pull requests); no FDAM/DAM/WD text; no members-only MPEG documents quoted (cite them by number only where the reference itself is acceptable)
- [ ] No non-public identifiers or locations (private spreadsheet IDs, archive names, local paths, campaign folders)
- [ ] No personal e-mail addresses other than contact lines already public in the legacy sources; author identity is the organisational noreply address
- [ ] Named persons: publishing a coordinator name or a per-person action list requires that person's agreement; until then the register leaves `coordinator` empty and the generated `docs/status/coordinator-actions.md` and `missing-evidence.md` show "UNASSIGNED"
- [ ] Details of unpublished amendments (scope, discrepancies, identifiers introduced only by an FDAM or WD) only with a WG 3 decision
- [ ] Public commit message: describes the change and links public sources; no internal finding IDs, no withdrawn proposals, no unverified claims
- [ ] Publication eligibility ([publication](publication.md)): `python -I tools/publication_check.py --restricted <restricted record> --commits <upstream base>..HEAD` reports 0 findings for the tree, the commit messages and the branch name to be published; the restricted record is kept outside the repository
- [ ] Format: `python -I tools/check_format.py --base <upstream base>` reports 0 findings (LF line endings, no trailing whitespace)
- [ ] REUSE: `python -I tools/check_reuse.py --base <upstream base>` reports 0 findings; pre-existing upstream files without licence information are listed as an open WG 3 decision, not relabelled
- [ ] REUSE ignore regions: a person has read the lines that `check_reuse.py` lists as not read by REUSE, and found no third-party or unpublished material
- [ ] Licensing clearance: the approver records the licensing decision (decision identifiers) in the approval record. A passing metadata check is not a licensing or legal clearance ([licensing](licensing.md) §5.3)
- [ ] Only the submission branch is pushed (never `--all` or `--mirror`); preparation branches and superseded candidates stay local

## 4 Approval record

Keep a record per action. Store it in a WG 3-controlled location and reference it, by identifier only, in the pull request or commit message. Fields:

| Field | Content |
|---|---|
| Action | e.g. "glTF-Community PR: Edition 1 migration" |
| Prepared commit / submission commit | SHA of each; tree identity confirmed (yes/no) |
| Evidence | validation report (validator commit, registry hash, counts); review record; publication check |
| Decisions | the decision IDs closed for this action |
| Approver | name, role, date |
| Submitter identity | account and Submitter entity under the CLA |

## 5 Order and dependencies

1. CLA accepted for the Submitter entity (`mpeg-systems`).
2. Prefix registration PR merged.
3. Edition 1 PR merged.
4. Edition 2 packages, each once its decisions are closed. The preparation branches are stacked on the Edition 1 commit. After each upstream merge, build the next submission branch afresh from the then-current upstream `main` plus the package tree (section 3). Never rebase or force-push.
5. Update PRs (one extension each).

If a Khronos migration deadline (none is in force at present; see registry/khronos.yaml) cannot be met because a gate item is open, the WG 3 convenor asks the glTF-Community maintainers for an extension. The request names the prepared packages and the reason, and it is itself an external communication under this gate.
