<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Update to MPEG_media (2nd edition)

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Second-edition revision of MPEG_media, to be submitted as a single-extension update.

## At a glance

| Item | Value |
|---|---|
| Register entry | 24 (update) |
| Edition | 2nd edition |
| ISO/IEC document | ISO/IEC 23090-14:2025 (2nd edition) |
| ISO stage | published 2025-11-07 |
| Clauses | 5.2.1, Tables 3-6 |
| Khronos | not registered |

## Specification and schema

- Schema: [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_media/) (ed-2; ISO Standards Maintenance Portal directory listing)
- Example: [Example in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/example_MPEG_media.json) (ed-2; example_MPEG_media.json in the 2nd-edition electronic insert)

## Khronos registration

- No earlier KhronosGroup/glTF pull request.
- Planned glTF-Community location: `extensions/MPEG/MPEG_media` (not yet submitted)
- Blocker: no staged 2nd-edition package (register submission_package.staging_branch null; verification.source unresolved)
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | verified | [Example in the ISO/IEC 23090-14:2025 electronic insert ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/example_MPEG_media.json) |
| Reference software | within two MPEG meetings (N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd) reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 glTF validator 1.1.1](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | not found | — |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | ISO/IEC 23090-14 as implemented in reference-v3.0 | identifier handled in pympegsd/exchange/__init__.py — Public snapshot of the MPEG GitLab reference software; the live GitLab state was not audited. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | verified | ISO/IEC 23090-14 as implemented in validator 1.1.1 | identifier handled in mpeg_data_access/mpeg_resource_loader.dart | 2026-12-11 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 test assets (public snapshots)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) | assets-main (ed-1); assets-1.0 (Amd 1) | not found | n/a | no test asset for the identifier in the public snapshots: ed-1 assets-main (interactivity only) and Amd 1 assets-1.0 — The live MPEG GitLab asset repositories were not audited and may contain later work. | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

None recorded.

## Known gaps and issues

- Update entry: evidence specific to the 2nd-edition changes is not separated from the base extension.
- startTime/autoplay oneOf relaxed in ed.2
- glTF-Community: an update PR must contain only this one extension

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | mpeg-approved |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | none |
| Blocked by | missing-deliverable |

## Help close the gaps

- Report implementation or conformance evidence: [implementation evidence form](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml)
- Propose a test scenario: [test scenario form](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml)
- Report a discrepancy between the standard, a schema and this repository: [normative discrepancy form](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml)
- Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
