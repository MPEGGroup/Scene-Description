<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# MPEG_sampler_YCbCr

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Adds YCbCr sampler conversion information for textures.

## At a glance

| Item | Value |
|---|---|
| Register entry | 16 (extension) |
| Edition | 2nd edition |
| ISO/IEC document | ISO/IEC 23090-14:2025 (2nd edition) |
| ISO stage | published 2025-11-07 |
| Clauses | G.2, Table 70 |
| Khronos | earlier PR open ([#2536](https://github.com/KhronosGroup/glTF/pull/2536)) |

## Specification and schema

- Schema: [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_sampler_YCbCr/) (ed-2; ISO Standards Maintenance Portal directory listing)
- Example: [Example in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) (ed-2; file example_MPEG_sampler_YCbCr*.json in the directory listing)

## Khronos registration

- Earlier pull request: [KhronosGroup/glTF#2536](https://github.com/KhronosGroup/glTF/pull/2536) — open (no Khronos review; CLA unsigned by most contributors)
- Disposition: keep open until the glTF-Community PR exists; then comment with link (needs approval)
- Planned glTF-Community location: `extensions/MPEG/MPEG_sampler_YCbCr` (not yet submitted)
- Blocker: package schema lacks the glTFProperty base of the published ISO/IEC schema
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | verified | [Example in the ISO/IEC 23090-14:2025 electronic insert ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) |
| Reference software | within two MPEG meetings (N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd) reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | in review | [MPEGGroup/glTF-Validator pull request 1 b1f6230](https://github.com/MPEGGroup/glTF-Validator/pull/1) |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | not found | — |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | ISO/IEC 23090-14 as implemented in reference-v3.0 | identifier handled in pympegsd/exchange/gltf/ycbcr_sampler.py — Public snapshot of the MPEG GitLab reference software; the live GitLab state was not audited. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | not found | ISO/IEC 23090-14 as implemented in validator 1.1.1 | rules present but registered under a misspelt identifier; mpeg_extensions/MPEG_sampler_ycbcr/mpeg_sampler_ycbcr.dart — Extension registered under the misspelt name 'MPEG_sampler_YCbrCr'; documents using MPEG_sampler_YCbCr are not matched (see docs/known-discrepancies.md). | 2026-12-11 |
| Validator | MPEGGroup GitHub | [MPEGGroup/glTF-Validator pull request 1](https://github.com/MPEGGroup/glTF-Validator/pull/1) | b1f6230 | in review | ISO/IEC 23090-14 (not stated) | PR files: implementation and unit test for the identifier — Public contribution towards KhronosGroup/glTF-Validator (WG 3 N1771 clause 6.1.2); not an ISO/IEC deliverable. Head b1f6230 includes the 5G-MAG review fixes. No CI run yet; licensing of the sources (derived from the ISO/IEC 23090-24 Amd 1 validator 1.1.1, BSD-3-Clause) pending a decision. Not verified conformance. | 2026-12-15 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 test assets (public snapshots)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) | assets-main (ed-1); assets-1.0 (Amd 1) | not found | n/a | no test asset for the identifier in the public snapshots: ed-1 assets-main (interactivity only) and Amd 1 assets-1.0 — The live MPEG GitLab asset repositories were not audited and may contain later work. | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Implementation | 5G-MAG | [rt-xr-gITFast (glTFast fork)](https://github.com/5G-MAG/rt-xr-gITFast/blob/e96e67505122ee2ad77d16d47280f0c73ee5052a/Packages/com.unity.cloud.gltfast/Runtime/Scripts/Mpeg/MPEGGltfImport.cs#L193-L213) | e96e675 (rt-xr/development) | verified | ISO/IEC 23090-14:2024(E) (29 code comments), one comment cites :2025 | Extensions.cs; Mpeg/MPEGGltfImport.cs; Mpeg/Media/VideoTexture.cs — ycbcrModel/ycbcrRange applied; swizzle/chroma offsets ignored. | 2026-12-11 |
| Implementation | 5G-MAG | [rt-xr-unity-player](https://github.com/5G-MAG/rt-xr-unity-player/blob/v1.2.0-rc1/docs/mpeg-extensions-status.md) | v1.2.0-rc1 | claimed, not verified | ISO/IEC 23090-14:2025 (second edition) | docs/mpeg-extensions-status.md — Parsing yes, runtime partial (planar 4:2:0). Runtime code lives in rt-xr-gITFast; device behaviour not verified by this audit. | 2026-12-11 |
| Reference scenes / content | 5G-MAG | [rt-xr-content](https://github.com/5G-MAG/rt-xr-content/blob/6c04a78a14b66f2ba544d78f3e02d81cd912a6b2/TV/scene_ycbcr.gltf) | 6c04a78 (main) | verified | ISO/IEC 23090-14:2024(E) (PRs #41, #47) | TV/scene_ycbcr.gltf, TV/scene_ycbcr_44k.gltf — 2 scene(s) on main list it in extensionsUsed. Added by PR #47. | 2026-12-11 |
| Implementation | 5G-MAG | [rt-xr-maf-native](https://github.com/5G-MAG/rt-xr-maf-native/blob/e21d04603e682475c53fba0247e80860f0d90e51/subprojects/avpipeline/src/Decoder.cpp) | e21d046 (main; release tag '7' = 28c0125) | verified | ISO/IEC 23090-14:2024 (code comments); README links edition 1 | subprojects/avpipeline/src/Decoder.cpp — Decoder keeps YCbCr planes; conversion left to renderer per MPEG_sampler_YCbCr. | 2026-12-11 |
| Validator (external) | 5G-MAG | [mpegi-sd-validator (closed PR rt-xr-content#45)](https://github.com/5G-MAG/rt-xr-content/blob/ad15edb8f505e91b941b3268b7535daa556fbc93/tools/mpegi-sd-validator/src/mpegi_sd_validator/extensions.py) | ad15edb (PR #45 head; closed unmerged) | not found | undated 'ISO/IEC 23090-14'; governs-table built on 'the PDF' dated 2024-04 (= 23090-14:2024(E) draft of ed. 2); schemas MPEGGroup/Scene-Description@5e39101 | tools/mpegi-sd-validator: known name only (no schema in MPEG repo) — Not found on any branch; the code was seen only at the head of pull request 45, closed unmerged on 2026-10-24 with changes requested. | 2026-12-11 |
| Validator (external) | 5G-MAG | [5G-MAG/glTF-Validator fork (PR #9, branch feature/scene-validator)](https://github.com/5G-MAG/glTF-Validator/blob/c7a14ca8cfc14d6e6c2d04a8e33c04bcdbcfaafc/lib/src/ext/MPEG_sampler_ycbcr/mpeg_sampler_ycbcr.dart) | c7a14ca | in review | undated ISO/IEC 23090-14 (clause numbers per commit) | lib/src/ext/MPEG_sampler_ycbcr/ — Open PR #9 on top of unmerged MPEGGroup/glTF-Validator#1; same tree as MPEGGroup/glTF-Validator#1 head b1f6230 since 2026-12-14; absent from fork branches main/development. Directory lower-case; identifier 'MPEG_sampler_YCbCr'. | 2026-12-11 |

## Known gaps and issues

- ISO/IEC 23090-24 Amd 1 validator 1.1.1 registers 'MPEG_sampler_YCbrCr' instead of MPEG_sampler_YCbCr.
- README says MPEG_MPEG_sampler_YCbCr 9 times (corrected on the fix branch, class B); schema title empty
- License section missing in source; added with the standard MPEG notice (confirm)
- no conformance/reference-software reference in README
- #2282 (2023 draft) open and superseded
- package schema lacks the glTFProperty base (allOf) of the published ISO/IEC 23090-14:2025 schema (electronic insert ed-2/en/MPEG_sampler_YCbCr/); otherwise identical. Align the package with the ISO schema (WG 3 to confirm)

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | mpeg-approved |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | legacy-open |
| Blocked by | decision-pending |

## Issues and feedback

Questions, defects and contributions for `MPEG_sampler_YCbCr` are tracked as GitHub issues in this repository (a GitHub account is needed to open one). The links open the right form with the extension already filled in. This repository is public: post only information that is eligible for publication ([publication rules](../publication.md)).

- [Open issues for MPEG_sampler_YCbCr](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen%20%28%22MPEG_sampler_YCbCr%22%20OR%20label%3A%22ext%3AMPEG_sampler_YCbCr%22%29) ([all, including closed](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20%28%22MPEG_sampler_YCbCr%22%20OR%20label%3A%22ext%3AMPEG_sampler_YCbCr%22%29))
- Khronos migration of this extension: [issue #31](https://github.com/MPEGGroup/Scene-Description/issues/31)
- [Ask a question or give feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml&title=%5BFeedback%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): questions, suggestions, unclear documentation
- [Report a defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml&title=%5BDefect%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): a schema, example, README, tool or page of this repository is wrong
- [Report a normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml&title=%5BDiscrepancy%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): the standard, a schema and this repository disagree
- [Report a validator issue](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml&title=%5BValidator%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): glTF-Validator support for MPEG extensions: false errors, missing checks, test files
- [Add implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml&title=%5BEvidence%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): an implementation, validator, content or demonstration exists
- [Contribute conformance material](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml&title=%5BConformance%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): conformance streams, test assets or expected results
- [Propose a test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml&title=%5BTest%20scenario%5D%20MPEG_sampler_YCbCr%3A%20&extension=MPEG_sampler_YCbCr): content an implementation should process
- Other kinds of issue: [all forms](../feedback.md#which-form)

Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
