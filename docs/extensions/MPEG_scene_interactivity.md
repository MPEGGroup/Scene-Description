<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# MPEG_scene_interactivity

Generated 2026-12-15 by `tools/environment.py` from the public register (proposed; not yet approved by WG 3). The ISO/IEC text is authoritative for normative content.

Defines scene-level interactivity: behaviours composed of triggers and actions.

## At a glance

| Item | Value |
|---|---|
| Register entry | 12 (extension, feature group MPEG_interactivity) |
| Edition | 2nd edition + Amd 1 |
| ISO/IEC document | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) |
| ISO stage | 60.00 under publication since 2026-11-18 (ISO 90213) |
| Clauses | ISO/IEC 23090-14:2025 8.2.2.1, Tables 32-50; 8.2.3; A.13 (amendment pointers withheld until publication) |
| Khronos | earlier PR open ([#2503](https://github.com/KhronosGroup/glTF/pull/2503)) |

## Specification and schema

- Public extension package in this repository: [MPEG_interactivity/](../../MPEG_interactivity/)
- Schema: [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_interactivity/) (ed-2; ISO Standards Maintenance Portal directory listing)
- Schema: [ISO/IEC 23090-14:2025/Amd 1 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) (amd/1; ISO Standards Maintenance Portal directory listing (MPEG_interactivity.schema.json))
- Example: none found in [Examples in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) (checked 2026-12-11)

## Khronos registration

- Earlier pull request: [KhronosGroup/glTF#2503](https://github.com/KhronosGroup/glTF/pull/2503) — open (no Khronos review; CLA unsigned by most contributors)
- Disposition: keep open until the glTF-Community PR exists; then comment with link (needs approval)
- Planned glTF-Community location: `extensions/MPEG/MPEG_scene_interactivity` (not yet submitted)
- Blocker: folder split, file names
- Blocker: non-normative action properties
- Blocker: alignment with Amd 1 (details withheld until publication)
- Blocker: dependency declaration
- Procedure: [docs/khronos-submission.md](../khronos-submission.md)

## Required MPEG deliverables

Required by WG 3 N1771 (clauses 3.1 and 2.8). Only ISO/IEC deliverables and MPEG repositories count; external implementations are listed separately below. If a deliverable is missing, WG 3 N1771 clause 3.1 says the feature is expected to be removed, documented as a note in the draft standard. The N1896 draft proposes a recorded WG 3 decision instead ([docs/part24.md](../part24.md)).

For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Deliverable | Due | Status | Evidence |
|---|---|---|---|
| Example content | within one MPEG meeting (N1771 3.1) | not found | — |
| Reference software | within two MPEG meetings (N1771 3.1) | verified | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd) reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| Validator rules | within two MPEG meetings (conformance software, N1771 3.1) | not found | — |
| Test assets / conformance content | with the validator unit tests (N1771 2.8) | verified | [ISO/IEC 23090-24 Amd 1 assets assets-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |

### MPEG reference software and conformance evidence

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Reference software | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | ISO/IEC 23090-14 as implemented in reference-v3.0 | identifier handled in pympegsd/exchange/__init__.py — Public snapshot of the MPEG GitLab reference software; the live GitLab state was not audited. | 2026-12-11 |
| Validator | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | not found | n/a | no validation rules for the identifier in validator 1.1.1 (only referenced from the MPEG_anchor module) — The live MPEG GitLab validator was not audited and may contain later work. | 2026-12-11 |
| Test assets | ISO/IEC | [ISO/IEC 23090-24 Amd 1 assets](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | assets-1.0 | verified | ISO/IEC 23090-14 | archive entry interactivity/testAssetsInteractivity.zip | 2026-12-11 |

## External implementation experience

Independent implementations, content, authoring tools and demonstrations. They are useful implementation experience; they are **not** MPEG reference software and **not** proof of conformance.

| Kind | Provider | Evidence | Version | Status | Specification basis | Source and notes | Checked |
|---|---|---|---|---|---|---|---|
| Implementation | 5G-MAG | [rt-xr-gITFast (glTFast fork)](https://github.com/5G-MAG/rt-xr-gITFast/blob/e96e67505122ee2ad77d16d47280f0c73ee5052a/Packages/com.unity.cloud.gltfast/Runtime/Scripts/Extensions.cs#L125-L145) | e96e675 (rt-xr/development) | verified | ISO/IEC 23090-14:2024(E) (29 code comments), one comment cites :2025 | Extensions.cs; Mpeg/Interactivity/* — Triggers/actions/behaviors incl. ACTION_MEDIA. | 2026-12-11 |
| Implementation | 5G-MAG | [rt-xr-unity-player](https://github.com/5G-MAG/rt-xr-unity-player/blob/v1.2.0-rc1/docs/mpeg-extensions-status.md) | v1.2.0-rc1 | claimed, not verified | ISO/IEC 23090-14:2025 (second edition) | docs/mpeg-extensions-status.md — Parsing yes, runtime full. Runtime code lives in rt-xr-gITFast; device behaviour not verified by this audit. | 2026-12-11 |
| Reference scenes / content | 5G-MAG | [rt-xr-content](https://github.com/5G-MAG/rt-xr-content/blob/6c04a78a14b66f2ba544d78f3e02d81cd912a6b2/gravity/gravity.gltf) | 6c04a78 (main) | verified | ISO/IEC 23090-14:2024(E) (PRs #41, #47) | gravity/gravity.gltf, geometry/*, furnitures/* — 8 scene(s) on main list it in extensionsUsed. | 2026-12-11 |
| Validator (external) | 5G-MAG | [mpegi-sd-validator (closed PR rt-xr-content#45)](https://github.com/5G-MAG/rt-xr-content/blob/ad15edb8f505e91b941b3268b7535daa556fbc93/tools/mpegi-sd-validator/src/mpegi_sd_validator/extensions.py) | ad15edb (PR #45 head; closed unmerged) | not found | undated 'ISO/IEC 23090-14'; governs-table built on 'the PDF' dated 2024-04 (= 23090-14:2024(E) draft of ed. 2); schemas MPEGGroup/Scene-Description@5e39101 | tools/mpegi-sd-validator: INT-001..003, EXT-003, SCHEMA — Not found on any branch; the code was seen only at the head of pull request 45, closed unmerged on 2026-10-24 with changes requested. Resolves MPEG_interactivity.* vs MPEG_scene_interactivity.* schema naming. | 2026-12-11 |

## Known gaps and issues

- 6 $ref to MPEG_scene_interactivity.*.schema.json unresolved; files are named MPEG_interactivity.*
- Package to be aligned with Amd 1 (under publication) before submission
- non-normative avatar/permission properties in action schema
- #2279 (2023 draft) open and superseded
- README text to be aligned with Amd 1 (under publication) before submission

## Process status

How far the extension has progressed through the proposed procedure ([lifecycle](../lifecycle.md)).

| Item | Value |
|---|---|
| Lifecycle stage | published |
| Basis of the recorded stage | grandfathered (approved by WG 3 before these procedures; the ISO/IEC publication or ISO stage is the recorded basis). WG 3 decision reference pending (MPEG 157). Not a publication-gate approval; it does not establish eligibility for publication or for Khronos submission |
| Khronos state | legacy-open |
| Blocked by | decision-pending |

## Issues and feedback

Questions, defects and contributions for `MPEG_scene_interactivity` are tracked as GitHub issues in this repository (a GitHub account is needed to open one). The links open the right form with the extension already filled in. This repository is public: post only information that is eligible for publication ([publication rules](../publication.md)).

- [Open issues for MPEG_scene_interactivity](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen%20%28%22MPEG_scene_interactivity%22%20OR%20label%3A%22ext%3AMPEG_scene_interactivity%22%29) ([all, including closed](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20%28%22MPEG_scene_interactivity%22%20OR%20label%3A%22ext%3AMPEG_scene_interactivity%22%29))
- Khronos migration of this extension: [issue #29](https://github.com/MPEGGroup/Scene-Description/issues/29)
- [Ask a question or give feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml&title=%5BFeedback%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): questions, suggestions, unclear documentation
- [Report a defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml&title=%5BDefect%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): a schema, example, README, tool or page of this repository is wrong
- [Report a normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml&title=%5BDiscrepancy%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): the standard, a schema and this repository disagree
- [Report a validator issue](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml&title=%5BValidator%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): glTF-Validator support for MPEG extensions: false errors, missing checks, test files
- [Add implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml&title=%5BEvidence%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): an implementation, validator, content or demonstration exists
- [Contribute conformance material](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml&title=%5BConformance%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): conformance streams, test assets or expected results
- [Propose a test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml&title=%5BTest%20scenario%5D%20MPEG_scene_interactivity%3A%20&extension=MPEG_scene_interactivity): content an implementation should process
- Other kinds of issue: [all forms](../feedback.md#which-form)

Contribution workflow: [docs/contributor-workflow.md](../contributor-workflow.md)
