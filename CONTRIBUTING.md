<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Contributing to MPEGGroup/Scene-Description

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This repository holds public information on the MPEG glTF 2.0 extensions of
ISO/IEC 23090-14 (MPEG-I Scene Description) and the proposed procedures in
[PROCEDURES.md](PROCEDURES.md).

## What this repository can and cannot do

- Public comments, questions and corrections are welcome as issues.
- Changes to ISO/IEC 23090-14 or 23090-24 are decided only by WG 3, on the
  basis of MPEG input contributions. An issue or pull request here is not an
  MPEG contribution; a member who wishes to pursue it brings it to an MPEG
  meeting.
- Normative identifiers (extension names, clause numbers, document numbers)
  shall not be changed here except to match the ISO/IEC text.
- Do not post members-only documents, personal e-mail addresses or private
  correspondence.

## Issues

Choose the matching form under "New issue":

| Form | Use for |
| --- | --- |
| New MPEG extension | Proposing or tracking a new extension (TuC → WD) |
| Extension update | Changes to an existing extension |
| Khronos migration | Moving an Edition 1 extension from KhronosGroup/glTF to KhronosGroup/glTF-Community |
| Khronos registration | Prefix registration or a glTF-Community submission |
| Validator contribution | glTF Validator rules and test cases |
| Conformance and test assets | ISO/IEC 23090-24 material, scenarios, assets |
| Normative maintenance | Defects in the ISO/IEC text or schemas |
| Licensing and provenance | Copyright, licence, CLA, contributor questions |
| External review comments | Comments from Khronos reviewers or the public |

Blank issues are disabled so that the register fields are always collected.

## Pull requests

From a fork, and especially for a first pull request, read
[docs/external-contributions.md](docs/external-contributions.md). It covers
what happens after you open the pull request, which steps are yours and
which a maintainer's, and why checks may wait for a maintainer. To run the
CI checks on your own computer first, see
[docs/local-validation.md](docs/local-validation.md).

1. Work on a branch; one topic per pull request.
2. Complete the pull request template. For extension packages use
   `?template=extension-package.md`; for procedure pages use
   `?template=procedures.md`.
3. Do not rewrite published history (no force-push to shared branches).
4. Every new Markdown file starts with the SPDX header used in this repository
   (see [docs/licensing.md](docs/licensing.md#5-machine-readable-representation-spdx--reuse)).
5. Relative links shall resolve.
6. Changes to `docs/` keep the "Status: PROPOSED" line until WG 3 approval and
   update [docs/traceability.md](docs/traceability.md) if a mapped clause
   moves.

## Review and merge

Pull requests are reviewed by the role holders in
[docs/governance.md](docs/governance.md#2-roles). Procedure changes are merged
only when consistent with the applicable MPEG output document; extension
status changes only when supported by an MPEG output document or a
verifiable pull-request state.

## Submissions to Khronos

Pull requests to KhronosGroup/glTF-Community are opened only by the
repository submitter from the WG 3 identity; see
[docs/khronos-submission.md](docs/khronos-submission.md). Individual
contributors shall not submit MPEG extensions to Khronos on their own account.
