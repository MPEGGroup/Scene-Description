<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# MPEG_gaussian_splatting_transport

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Adds transport and streaming capabilities to KHR_gaussian_splatting.

## At a glance

| Item | Value |
|---|---|
| Register entry | 17 (extension) |
| Edition | 2nd edition + Amd 1 |
| ISO/IEC document | ISO/IEC 23090-14:2025/Amd 1 (FDAM) |
| ISO stage | 60.00 under publication since 2026-11-18 (ISO 90213) |
| Clauses | Amendment 1 (pointers withheld until publication) |
| Khronos | earlier PR open ([#2573](https://github.com/KhronosGroup/glTF/pull/2573)) |

## Specification and schema

- Schema: [ISO/IEC 23090-14:2025/Amd 1 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) (amd/1; ISO Standards Maintenance Portal directory listing (MPEG_gaussian_splatting_transport.schema.json))
- Example: none found in [Examples in the ISO/IEC 23090-14:2025/Amd 1 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/examples/) (checked 2026-12-11)

## Khronos registration

- Earlier pull request: [KhronosGroup/glTF#2573](https://github.com/KhronosGroup/glTF/pull/2573) — open (no Khronos review; CLA unsigned by most contributors)
- Disposition: keep open until the glTF-Community PR exists; then comment with link (needs approval)
- Planned glTF-Community location: `extensions/MPEG/MPEG_gaussian_splatting_transport` (not yet submitted)
- Blocker: reference schema form
- Blocker: confirmations
- Blocker: dependency declaration
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | not found | — |
| Reference software | within two MPEG meetings (N1771 3.1) | not found | — |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | not found | — |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | not found | — |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | not found | n/a | identifier not found in reference-v3.0 — The live MPEG GitLab reference software was not audited and may contain later work. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | not found | n/a | no validation rules for the identifier in validator 1.1.1 — The live MPEG GitLab validator was not audited and may contain later work. | 2026-12-11 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 test assets (public snapshots)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) | assets-main (ed-1); assets-1.0 (Amd 1) | not found | n/a | no test asset for the identifier in the public snapshots: ed-1 assets-main (interactivity only) and Amd 1 assets-1.0 — The live MPEG GitLab asset repositories were not audited and may contain later work. | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

None recorded.

## Known gaps and issues

- No reference software, validator or asset coverage in the public ISO/IEC 23090-24 Amd 1 snapshots.
- No 5G-MAG Reference Tools implementation found (audit 2026-12-11).
- Package to be aligned with Amd 1 (under publication) before submission
- depends on KHR_gaussian_splatting (KhronosGroup/glTF#2490, merged)
- #2573 also edits the legacy extension index (not carried over)

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | mpeg-approved |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | legacy-open |
| Blocked by | decision-pending |

## Issues and feedback

Questions, defects and contributions for `MPEG_gaussian_splatting_transport` are tracked as GitHub issues in this repository (a GitHub account is needed to open one). The links open the right form with the extension already filled in. This repository is public: post only information that is eligible for publication ([publication rules](../publication.md)).

- [Open issues for MPEG_gaussian_splatting_transport](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen%20%28%22MPEG_gaussian_splatting_transport%22%20OR%20label%3A%22ext%3AMPEG_gaussian_splatting_transport%22%29) ([all, including closed](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20%28%22MPEG_gaussian_splatting_transport%22%20OR%20label%3A%22ext%3AMPEG_gaussian_splatting_transport%22%29))
- Khronos migration of this extension: [issue #33](https://github.com/MPEGGroup/Scene-Description/issues/33)
- [Ask a question or give feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml&title=%5BFeedback%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): questions, suggestions, unclear documentation
- [Report a defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml&title=%5BDefect%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): a schema, example, README, tool or page of this repository is wrong
- [Report a normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml&title=%5BDiscrepancy%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): the standard, a schema and this repository disagree
- [Report a validator issue](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml&title=%5BValidator%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): glTF-Validator support for MPEG extensions: false errors, missing checks, test files
- [Add implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml&title=%5BEvidence%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): an implementation, validator, content or demonstration exists
- [Contribute conformance material](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml&title=%5BConformance%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): conformance streams, test assets or expected results
- [Propose a test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml&title=%5BTest%20scenario%5D%20MPEG_gaussian_splatting_transport%3A%20&extension=MPEG_gaussian_splatting_transport): content an implementation should process
- Other kinds of issue: [all forms](../feedback.md#which-form)

Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
