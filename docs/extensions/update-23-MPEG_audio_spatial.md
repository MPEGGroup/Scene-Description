<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Update to MPEG_audio_spatial (2nd edition)

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Second-edition revision of MPEG_audio_spatial, to be submitted as a single-extension update.

## At a glance

| Item | Value |
|---|---|
| Register entry | 23 (update) |
| Edition | 2nd edition |
| ISO/IEC document | ISO/IEC 23090-14:2025 (2nd edition) |
| ISO stage | published 2025-11-07 |
| Clauses | 5.4.1, Tables 13-18 |
| Khronos | not registered |

## Specification and schema

- Schema: [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_audio_spatial/) (ed-2; ISO Standards Maintenance Portal directory listing)
- Example: [Example in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/example_MPEG_audio_spatial.json) (ed-2; example_MPEG_audio_spatial.json in the 2nd-edition electronic insert)

## Khronos registration

- No earlier KhronosGroup/glTF pull request.
- Planned glTF-Community location: `extensions/MPEG/MPEG_audio_spatial` (not yet submitted)
- Blocker: 2nd-edition schema and README not on GitHub (register decisions_pending)
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | verified | [Example in the ISO/IEC 23090-14:2025 electronic insert ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/example_MPEG_audio_spatial.json) |
| Reference software | within two MPEG meetings (N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd) reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | not found | — |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | not found | — |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | ISO/IEC 23090-14 as implemented in reference-v3.0 | identifier handled in pympegsd/exchange/gltf/spatialaudio.py — Public snapshot of the MPEG GitLab reference software; the live GitLab state was not audited. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | not found | n/a | no validation rules for the identifier in validator 1.1.1 — The live MPEG GitLab validator was not audited and may contain later work. | 2026-12-11 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 test assets (public snapshots)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) | assets-main (ed-1); assets-1.0 (Amd 1) | not found | n/a | no test asset for the identifier in the public snapshots: ed-1 assets-main (interactivity only) and Amd 1 assets-1.0 — The live MPEG GitLab asset repositories were not audited and may contain later work. | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

None recorded.

## Known gaps and issues

- Update entry: evidence specific to the 2nd-edition changes is not separated from the base extension.
- isCluster, clusterProperties, targetSampleRate added in ed.2
- glTF-Community: an update PR must contain only this one extension

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | mpeg-approved |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | none |
| Blocked by | missing-deliverable |

## Issues and feedback

Questions, defects and contributions for `MPEG_audio_spatial` are tracked as GitHub issues in this repository (a GitHub account is needed to open one). The links open the right form with the extension already filled in. This repository is public: post only information that is eligible for publication ([publication rules](../publication.md)).

- [Open issues for MPEG_audio_spatial](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen%20%28%22MPEG_audio_spatial%22%20OR%20label%3A%22ext%3AMPEG_audio_spatial%22%29) ([all, including closed](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20%28%22MPEG_audio_spatial%22%20OR%20label%3A%22ext%3AMPEG_audio_spatial%22%29))
- Khronos migration of this extension: [issue #38](https://github.com/MPEGGroup/Scene-Description/issues/38)
- [Ask a question or give feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml&title=%5BFeedback%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): questions, suggestions, unclear documentation
- [Report a defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml&title=%5BDefect%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): a schema, example, README, tool or page of this repository is wrong
- [Report a normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml&title=%5BDiscrepancy%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): the standard, a schema and this repository disagree
- [Report a validator issue](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml&title=%5BValidator%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): glTF-Validator support for MPEG extensions: false errors, missing checks, test files
- [Add implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml&title=%5BEvidence%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): an implementation, validator, content or demonstration exists
- [Contribute conformance material](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml&title=%5BConformance%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): conformance streams, test assets or expected results
- [Propose a test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml&title=%5BTest%20scenario%5D%20MPEG_audio_spatial%3A%20&extension=MPEG_audio_spatial): content an implementation should process
- Other kinds of issue: [all forms](../feedback.md#which-form)

Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
