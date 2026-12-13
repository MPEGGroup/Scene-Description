<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Maintenance of published extensions and Khronos migration tracking

Status: proposed, not yet approved by WG 3.

This page covers extensions after they leave MPEG development: extensions in
published ISO/IEC text, extensions hosted by Khronos (legacy
KhronosGroup/glTF `extensions/2.0/Vendor/` or glTF-Community
`extensions/MPEG/`), and legacy KhronosGroup/glTF pull requests. New
extensions follow [extension-development](extension-development.md).

## 1 Migration tracking in the register

The register (`registry/extensions.yaml`) is the single tracking record. The
status pages in `docs/status/` are generated from it and are never edited by
hand.

| `registration_status` | Meaning | Evidence needed to enter the state |
|---|---|---|
| `in-development` | MPEG development; no Khronos package | WG 3 document that starts the work |
| `published-legacy` | Hosted in KhronosGroup/glTF `extensions/2.0/Vendor/` | merged legacy pull request |
| `staged-migration` | glTF-Community migration branch prepared and validated | staging branch, commit and validation report |
| `staged-new` | glTF-Community package for a not-yet-hosted extension prepared | staging branch, commit and validation report |
| `submitted` | glTF-Community pull request open | pull-request number in `community.pr`; approval record ([gate](submission-approval-gate.md)) |
| `merged` | merged in glTF-Community | merge commit; `community.pr` |
| `blocked` | waiting for an external dependency (prefix, CLA, Khronos decision) | the dependency, in `open_issues` |
| `superseded` | replaced by another entry or by a later hosted version | `superseded_by` |
| `not-started` | no work yet | none |

`khronos_legacy.disposition` records what happens to the legacy location
(folder replaced by a link after the community merge; legacy pull request left
open, commented or closed by decision of WG 3 leadership,
[khronos-submission](khronos-submission.md#9-legacy-khronosgroupgltf-pull-requests)).

Each status change is a pull request to this repository that updates the
register, regenerates `docs/status/` and names the evidence. The register
maintainer reviews it; a status change to `submitted` or `merged` also needs
the approval record of the gate.

## 2 Kinds of maintenance change

| Class | Change | Examples | Normative effect | Process |
|---|---|---|---|---|
| A | Mechanical correction with demonstrated equivalence | invalid JSON syntax, `$ref` case, broken links, encoding | none; validator before and after | package fix, independent review |
| B | Editorial correction | README title not equal to the identifier, typo in a table caption | none | package fix, independent review; coordinator informed |
| C | Change of schema constraints, names or semantics | new or removed property, renamed file referenced by implementations | yes | ISO maintenance (erratum, corrigendum or amendment) first; then a single-extension update pull request |
| D | Publication or licensing change | licence text, IP status section, publication of withheld values | none on the specification | WG 3 decision ([licensing](licensing.md), [publication](publication.md)) |

Rules:

1. A hosted extension is never changed with a normative effect (class C)
   before the corresponding ISO maintenance action is approved by WG 3.
2. Every class A or B correction records the equivalence evidence (validator
   reports before and after, or a field-by-field comparison) in
   `migration/packages/<package>/`.
3. A discrepancy between a package and the ISO/IEC text goes on the errata
   list with the decision taken. The package and the text are never silently
   aligned in either direction.
4. An update to a hosted extension is a single-extension pull request to
   glTF-Community.

## 3 Responsibilities and approval

| Step | Responsible | Approves | Record |
|---|---|---|---|
| Report a problem | anyone ([maintenance](../.github/ISSUE_TEMPLATE/10-maintenance.yml) or [normative discrepancy](../.github/ISSUE_TEMPLATE/04-normative-discrepancy.yml) issue) | — | issue |
| Classify (A/B/C/D) | register maintainer | coordinator of the extension | issue label and comment |
| Prepare the fix | coordinator or a volunteer | — | branch, `migration/packages/<package>/` |
| Independent review | someone other than the preparer | — | review comment with name, role and date |
| Normative decision (class C) | editors of ISO/IEC 23090-14 | WG 3 | WG 3 output document |
| Publication or licensing (class D) | BoG chair | WG 3 convenor | approval record |
| Submit to Khronos | authorised representative (official account) | WG 3 leadership | approval record ([gate](submission-approval-gate.md)) |
| Update the register | register maintainer | coordinator | pull request to this repository |

## 4 Periodic review

At every WG 3 meeting the BoG chair reports, from the register
([meeting report template](../templates/meeting-report.md)):

- status changes since the last meeting, and open Khronos pull requests;
- extensions blocked by external dependencies;
- open decisions with their owners;
- missing conformance and implementation evidence
  ([missing evidence](status/missing-evidence.md)).

Once a year, and after any change of the glTF-Community rules, all hosted
extensions are re-validated with the current validator
(`tools/mpeg_ext_validate.py`). The result is recorded in the register
(`last_verified`).

## 5 Conformance and implementation evidence

An extension is complete only with conformance evidence, test assets,
reference software and validator coverage (ISO/IEC 23090-24;
[conformance](conformance.md)). Schema validity is not conformance. The
register field `conformance` records each item with a public link; a missing
item is reported, not assumed.
