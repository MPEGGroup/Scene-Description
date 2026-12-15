<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Publication eligibility and the restricted record

Status: proposed, not yet approved by WG 3.

This repository is public. It holds only information that is eligible for
publication. MPEG work in progress (working drafts, amendments under ballot or
under publication, internal tracking) is often more detailed than what may be
published. This document defines how the two are kept apart.

## 1 Principles

1. Nothing is published only because it is useful. Publication needs a basis
   (§2).
2. When in doubt, the item is restricted until the WG 3 convenor or the
   delegated BoG chair records a decision.
3. Restricted information is never "hidden" in a public repository: not in
   comments, test fixtures, generated pages, commit messages or branch names.
   Every published commit is part of the public history
   ([submission-approval-gate](submission-approval-gate.md#3-publication-check-public-history-not-only-the-final-tree)).
4. Cite MPEG documents by number. Do not reproduce their content unless the
   document is publicly available or WG 3 authorises it.

## 2 Eligibility rules

An extension identifier, or a fact about it, is eligible for publication when
at least one of the following applies:

| Basis (`identifier_basis`) | Meaning | Reference to record |
|---|---|---|
| `iso-published` | Published ISO/IEC text (ISO stage 60.60) | Edition and year, e.g. `ISO/IEC 23090-14:2025` |
| `iso-electronic-insert` | ISO/IEC posted the identifier in an official public electronic insert on standards.iso.org (e.g. amendment schemas published before the amendment text) | URL of the electronic insert folder |
| `public-repository` | MPEG already disclosed it in a public repository, e.g. a pull request to KhronosGroup/glTF | Repository and pull-request number |
| `wg3-authorised` | WG 3 authorised publication before ISO publication | WG 3 output document or meeting decision |

The following are **not** eligible until ISO publication or WG 3 authorisation:

- identifiers that appear only in an unpublished text (WD, CD, DAM, FDAM, or a
  document at ISO stage 60.00 "under publication");
- clause, table and annex pointers into such a text, its normative wording, and
  discrepancies found by comparing it with public schemas;
- the scope of working drafts (which extensions an amendment will change);
- personal data that is not already public (e.g. coordinator assignments before
  WG 3 publishes them).

The ISO stage of a project, as shown on the public ISO project page, may be
published.

## 3 Public register and restricted record

| | Public register | Restricted record |
|---|---|---|
| Location | `registry/extensions.yaml` in this repository | Kept by the WG 3 leadership outside every public repository (for example the WG 3 document system); never committed here (`.gitignore` blocks `restricted/` and `*.restricted.yaml`) |
| Content | Entries with `publication.eligibility: public` | Restricted entries (same schema, `eligibility: restricted`), original values of withheld fields, identifiers declared as normative but not yet public, and terms that must not appear in public files |
| Used by | everyone; CI | WG 3 leadership, editors and coordinators, for internal checks and views |

Every register entry has a `publication` object:

| Field | Content |
|---|---|
| `eligibility` | `public` in the public register |
| `identifier_basis`, `reference` | §2 |
| `unpublished_source` | an unpublished normative source the entry also depends on (e.g. an amendment under publication), else null |
| `withheld` | dotted field paths (e.g. `iso.clauses`) whose public value is a neutral summary; the full value is in the restricted record |
| `release_condition` | the event after which withheld values may be published, e.g. ISO publication of the amendment |

Entry ids are never reused, including ids of retired entries and ids used in
the restricted record.

### 3.1 Restricted record format

A YAML document with these keys:

- `restricted_record_version`: integer (currently 1)
- `classification`: a restriction statement
- `normative_identifiers`: identifiers that are normative but not yet eligible
  for publication
- `restricted_terms`: phrases that must not occur in public files
- `entries`: complete register entries with `eligibility: restricted`
- `withheld_fields`: per public entry id, the original values of its withheld
  fields (`fields`) and the approved public values (`public_values`); a public
  value that differs from the approved one is a finding
- `public_terms`: parts of withheld values that are public on another basis
  (each with its basis, e.g. a property name in a public pull request); they
  are not scanned for

## 4 Tools

| Command | Purpose | Where |
|---|---|---|
| `python -I tools/registry_report.py --check` | schema, model and public eligibility rules | CI and locally |
| `python -I tools/publication_check.py` | the public rules, plus no tracked restricted record and no internal-view marker | CI and locally |
| `python -I tools/registry_report.py --check --restricted FILE` | consistency of the public register with the restricted record; the expected identifier set includes the restricted identifiers | locally, WG 3 leadership |
| `python -I tools/registry_report.py --restricted FILE --out DIR` | internal status views (marked RESTRICTED); refuses to write inside the repository | locally |
| `python -I tools/publication_check.py --restricted FILE --commits BASE..HEAD` | pins the public values of withheld fields; scans every tracked file name and text, the commit messages and the branch name for restricted identifiers, terms and withheld values (after normalising case, whitespace, escapes and Markdown); findings name the file and the rule, never the restricted text | locally, before each push to a public repository |
| `python -I tools/check_format.py --base BASE`, `python -I tools/check_reuse.py --base BASE` | text format and licence references of the files of the change | CI and locally |

The scan supplements the human publication review of the approval gate. It
does not replace it: a term list cannot recognise paraphrases.

## 5 Changing eligibility

1. Trigger: ISO publishes the amendment (stage 60.60), MPEG discloses an item in
   a public repository, or WG 3 authorises publication.
2. The register maintainer moves the entry or the withheld values from the
   restricted record into the public register, sets `identifier_basis` and
   `reference`, clears `withheld`, `unpublished_source` and
   `release_condition`, and removes released terms from the restricted record.
3. Run the commands of §4 with and without the restricted record. Regenerate
   `docs/status/`.
4. Open a pull request with the [procedures template](../.github/PULL_REQUEST_TEMPLATE/procedures.md)
   that cites the trigger.

Approval: the WG 3 convenor or the delegated BoG chair
([governance](governance.md)).

## 6 Operational channels

Every operational channel of this repository is public. The rules of §1 and §2
apply to each of them:

| Channel | Public content | Never |
|---|---|---|
| Branches and commit history | public register, procedures, generated views | restricted record, internal views, restricted identifiers or terms (also in commit messages and branch names) |
| Issues and pull requests | forms with the publication confirmation; the completeness check warns about e-mail addresses and members-only links | members-only documents, personal data, unpublished clause text |
| Labels and milestones | from `.github/labels.yml`, the public register and `registry/milestones.yaml` | names of restricted items |
| Project board fields | mirror of public register fields | restricted values, coordinator names not published by WG 3 |
| Workflow logs, job summaries and artifacts | results of checks on public files; reports from the public register; public pull-request states | anything from the restricted record (never available to CI) |
| Generated pages (`docs/status/`, README dashboard, `site/`) | allow-listed fields of public entries (the generator refuses non-public entries) | internal views (marked RESTRICTED; never written inside the repository) |

Internal operational views (status with the restricted record, internal
evidence, internal issues and decisions) are kept in controlled WG 3 storage,
generated locally with `--restricted` outside every repository. Before seed
issues or labels are created, `tools/bootstrap_github.py --restricted` scans the
plan; before a push, `tools/publication_check.py --restricted ... --commits`
scans the history.
