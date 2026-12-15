<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# MPEG_anchor

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Anchors nodes or the scene to trackables in the real world for augmented reality.

## At a glance

| Item | Value |
|---|---|
| Register entry | 9 (extension) |
| Edition | 2nd edition + Amd 1 |
| ISO/IEC document | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) |
| ISO stage | 60.00 under publication since 2026-11-18 (ISO 90213) |
| Clauses | ISO/IEC 23090-14:2025 8.1, Tables 27-31; A.11 (amendment pointers withheld until publication) |
| Khronos | earlier PR open ([#2575](https://github.com/KhronosGroup/glTF/pull/2575)) |

## Specification and schema

- Public extension package in this repository: [MPEG_anchor/](../../MPEG_anchor/)
- Schema: [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_anchor/) (ed-2; ISO Standards Maintenance Portal directory listing)
- Schema: [ISO/IEC 23090-14:2025/Amd 1 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) (amd/1; ISO Standards Maintenance Portal directory listing (MPEG_anchor.anchor.schema.json))
- Example: none found in [Examples in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) (checked 2026-12-11)

## Khronos registration

- Earlier pull request: [KhronosGroup/glTF#2575](https://github.com/KhronosGroup/glTF/pull/2575) — open (no Khronos review; CLA unsigned by most contributors)
- Disposition: keep open until the glTF-Community PR exists; then comment with link (needs approval)
- Planned glTF-Community location: `extensions/MPEG/MPEG_anchor` (not yet submitted)
- Blocker: coordinate/coordinates/geoCoordinate
- Blocker: schema file names
- Blocker: dependency declaration
- Blocker: alignment with Amd 1 (details withheld until publication)
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | not found | — |
| Reference software | within two MPEG meetings (N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd) reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 glTF validator 1.1.1](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | verified | [ISO/IEC 23090-24 Amd 1 assets assets-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | ISO/IEC 23090-14 as implemented in reference-v3.0 | identifier handled in pympegsd/exchange/__init__.py — Public snapshot of the MPEG GitLab reference software; the live GitLab state was not audited. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | verified | ISO/IEC 23090-14 as implemented in validator 1.1.1 | identifier handled in mpeg_extensions/MPEG_anchor/mpeg_anchor.dart | 2026-12-11 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 Amd 1 assets](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | assets-1.0 | verified | ISO/IEC 23090-14 | archive entry anchor/testAssetsAnchor.zip | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Implementation | 5G-MAG | [rt-xr-gITFast (glTFast fork)](https://github.com/5G-MAG/rt-xr-gITFast/blob/e96e67505122ee2ad77d16d47280f0c73ee5052a/Packages/com.unity.cloud.gltfast/Runtime/Scripts/Extensions.cs#L125-L145) | e96e675 (rt-xr/development) | verified | ISO/IEC 23090-14:2024(E) (29 code comments), one comment cites :2025 | Extensions.cs; Mpeg/Anchoring/* — All 8 trackable types have classes; MARKER_3D and APPLICATION runtime missing per status doc. | 2026-12-11 |
| Implementation | 5G-MAG | [rt-xr-unity-player](https://github.com/5G-MAG/rt-xr-unity-player/blob/v1.2.0-rc1/docs/mpeg-extensions-status.md) | v1.2.0-rc1 | claimed, not verified | ISO/IEC 23090-14:2025 (second edition) | docs/mpeg-extensions-status.md — Parsing yes, runtime partial; AR demo of PR #126 (slides) uses a floor-anchored video scene. Runtime code lives in rt-xr-gITFast; device behaviour not verified by this audit. | 2026-12-11 |
| Authoring tool | 5G-MAG | [rt-xr-blender-exporter](https://github.com/5G-MAG/rt-xr-blender-exporter/blob/8c55d7528f505c79c481ed3e084024bde68f5537/addons/io_scene_gltf2_mpeg/exp/mpeg_anchor.py) | 8c55d75 (main; latest release v1.1.0) | verified | undated ISO/IEC 23090-14 | exp/mpeg_anchor.py — Anchors defined in Blender (v1.1.0 release notes). | 2026-12-11 |
| Reference scenes / content | 5G-MAG | [rt-xr-content](https://github.com/5G-MAG/rt-xr-content/blob/6c04a78a14b66f2ba544d78f3e02d81cd912a6b2/anchoring/anchorTest_floor_n.gltf) | 6c04a78 (main) | verified | ISO/IEC 23090-14:2024(E) (PRs #41, #47) | anchoring/anchorTest_floor_n.gltf, anchoring/*, awards/*_anchoring.gltf, ar-video-plane/* — 29 scene(s) on main list it in extensionsUsed. | 2026-12-11 |
| Validator (external) | 5G-MAG | [mpegi-sd-validator (closed PR rt-xr-content#45)](https://github.com/5G-MAG/rt-xr-content/blob/ad15edb8f505e91b941b3268b7535daa556fbc93/tools/mpegi-sd-validator/src/mpegi_sd_validator/extensions.py) | ad15edb (PR #45 head; closed unmerged) | not found | undated 'ISO/IEC 23090-14'; governs-table built on 'the PDF' dated 2024-04 (= 23090-14:2024(E) draft of ed. 2); schemas MPEGGroup/Scene-Description@5e39101 | tools/mpegi-sd-validator: ANC-001..008, REPO-CONFLICT, SCHEMA — Not found on any branch; the code was seen only at the head of pull request 45, closed unmerged on 2026-10-24 with changes requested. Repository governs per tool table. | 2026-12-11 |

## Known gaps and issues

- ed.2 state is not submitted separately; the package carries the consolidated ed.2 + Amd 1 text
- $ref case mismatch MPEG_recommendedSpatialComputingConfig vs lowercase file names (#2575): corrected on fix branch (class A, 5 refs)
- schema MPEG_anchor.anchor.schema.json (#2575) describes property light as referring to non-existent MPEG_lights_video_based; ed.2 Table 28 says MPEG_lights_texture_based
- schema files MPEG_recommendedspatialcomputingconfig.* do not carry the extension name (property schemas)
- #2501 closed duplicate; #2276 (2023 draft) open and superseded
- trackable schema: type 6 requires geoCoordinate but the property is coordinate; ed.2 Table 29 names it coordinates (WG 3 decision needed)

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | published |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | legacy-open |
| Blocked by | decision-pending |

## Issues and feedback

Questions, defects and contributions for `MPEG_anchor` are tracked as GitHub issues in this repository (a GitHub account is needed to open one). The links open the right form with the extension already filled in. This repository is public: post only information that is eligible for publication ([publication rules](../publication.md)).

- [Open issues for MPEG_anchor](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen%20%28%22MPEG_anchor%22%20OR%20label%3A%22ext%3AMPEG_anchor%22%29) ([all, including closed](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20%28%22MPEG_anchor%22%20OR%20label%3A%22ext%3AMPEG_anchor%22%29))
- Khronos migration of this extension: [issue #35](https://github.com/MPEGGroup/Scene-Description/issues/35)
- [Ask a question or give feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml&title=%5BFeedback%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): questions, suggestions, unclear documentation
- [Report a defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml&title=%5BDefect%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): a schema, example, README, tool or page of this repository is wrong
- [Report a normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml&title=%5BDiscrepancy%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): the standard, a schema and this repository disagree
- [Report a validator issue](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml&title=%5BValidator%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): glTF-Validator support for MPEG extensions: false errors, missing checks, test files
- [Add implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml&title=%5BEvidence%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): an implementation, validator, content or demonstration exists
- [Contribute conformance material](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml&title=%5BConformance%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): conformance streams, test assets or expected results
- [Propose a test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml&title=%5BTest%20scenario%5D%20MPEG_anchor%3A%20&extension=MPEG_anchor): content an implementation should process
- Other kinds of issue: [all forms](../feedback.md#which-form)

Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
