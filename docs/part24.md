<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Part 24: test scenarios, assets, reference software and validator

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This page links ISO/IEC 23090-14 (Part 14) extension development to the ISO/IEC 23090-24 (Part 24) deliverables.
It summarises the approved procedures in **WG 3 N1771 / MDS 26163** ("Procedures for test scenarios and reference
software development for MPEG-I Scene Description", approved 2026-06-08). Those procedures are authoritative. The
MPEG 156 output list names a successor, WG 3 N1897 / MDS 26788; reconcile this page with it when it is issued. The
development repositories in MPEG GitLab keep their own authoritative content; this page only provides navigation.

## 1 What every extension owes Part 24

Every extension in ISO/IEC 23090-14 is expected to provide the following (N1771 clause 3.1; N1896 editor's draft
clause 5):

| Deliverable | Due | Where it goes |
| --- | --- | --- |
| Schema (in the standard and as a JSON document), semantics, processing model, conformance requirements | before the extension leaves the TuC | MPEG documents; published schemas on the [ISO site](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) and in this repository |
| Example content that uses the extension | within **one** MPEG meeting after the technology is added | MPEG GitLab [software/assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/assets) |
| Reference implementation in the reference software, and in the conformance software | within **two** MPEG meetings | MPEG GitLab [software/reference](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/reference) and [23090-24-gltf-validator](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-gltf-validator) |
| Carriage: a sample file for each new format definition, integrated with the reference software; carriage library code advised | with the reference implementation | MPEG GitLab [23090-24-carriage](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-carriage) |
| Validator unit tests with the test content | with the validator implementation | MPEG GitLab [23090-24-gltf-validator](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-gltf-validator) |

If a deliverable is missing, it is recorded in the draft and in the register.

- N1771 says the feature is "expected to be removed".
- The N1896 editor's draft requires a recorded WG 3 decision instead: retain, return to the TuC, defer or remove
  ([extension-development.md](extension-development.md#5-delivery-obligations)).

The register shows each extension's status for these deliverables: see the
[extension register](../README.md#3-mpeg-extension-register) and [implementations.md](implementations.md).

## 2 Test scenarios

- An extension is supported by one or more well-defined, agreed scenarios (N1771 clause 2.2).
- A new scenario is proposed through an input contribution to an MPEG meeting. The issue form
  [Test scenario](../.github/ISSUE_TEMPLATE/11-test-scenario.yml) prepares it, using the N1771 template: title,
  description, required test assets, current support, and criteria.
- Agreed scenarios are kept in [MPEG GitLab: test-assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/test-assets).
- **Meeting the reference-software requirement.** It is enough to show that the reference software correctly
  processes the test scenario.
  - The scenario has at least one glTF scene description, in textual format, that uses the extension.
  - It should build on an available asset.
  - It states its dependencies on other extensions.
  - N1771 marks this procedure as "recommended, but needs final verification".
- Example from N1771: a video-texture scenario extends the `conferenceroom` asset with a video texture that shows
  `bbb.mp4` on a rectangular mesh. N1771 writes the extension as `MPEG_video_texture`; the normative identifier is
  `MPEG_texture_video` ([known discrepancies](known-discrepancies.md)).

## 3 Test assets

- **Available assets** (N1771 clause 2.6): conference room, living room, island, chair, `bbb.mp4`, a longdress point
  cloud frame, the scenario 11 forest scene with spatial audio, and the clustered spatial audio scene. Licences are
  as stated per asset; several are under CC BY 4.0.
- **Uploading.** Create a new branch in
  [software/assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/assets) with a README that
  describes the asset and the extensions it uses, and push large binaries with Git LFS. A supporting input
  contribution is possible but not advised (N1771 clause 5.5).
- **Calls for test data** (N1771 clause 2.4): 2D overlays and video textures, captured 2D/3D content, game content,
  cinematographic scenes, VR, mesh and point cloud content.
- **Large 3D scan datasets** (N1771 clause 2.9): the 3RScan and 3DSSG datasets are converted to glTF with the
  [gltfconversiontool](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/gltfconversiontool).
- **Public snapshots** of the assets are published with ISO/IEC 23090-24:
  [assets-main](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) and
  [Amd 1 assets-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/).

Restricted assets are not copied into this public repository. External reference scenes, for example 5G-MAG
`rt-xr-content`, become MPEG test assets only through an input contribution ([ecosystem.md](ecosystem.md)).

## 4 Validator development

The conformance software extends the Khronos glTF-Validator (Dart). For each extension (N1771 clause 2.8):

1. create sample glTF files that use the extension;
2. generate a validation report for each sample file;
3. create an `asset.json` with the paths to the sample files;
4. implement the test scripts (one Dart test file per extension, for example `mpeg_media_test.dart`, with a data
   folder);
5. run `dart run` in the root folder of the glTF-Validator.

Test content used to validate an extension in the validator must come with a unit test and be hosted with it.

**Upstream promotion** (N1771 clause 6.1): the MPEG extensions are contributed to KhronosGroup/glTF-Validator
through a fork in MPEGGroup ([MPEGGroup/glTF-Validator](https://github.com/MPEGGroup/glTF-Validator), PR 1 open).
Committers sign the Khronos open-source CLA when they open the pull request upstream. The licence model for the
upstream contribution is an open liaison item ([liaison-history.md](liaison-history.md)).

## 5 GitLab conventions

These apply to the MPEG GitLab software repositories (N1771 clause 5).

- **Commit message:** `<optional WIP> <type>(#<issue id> <optional scope>): <description>`, where type is one of
  `feat`, `fix`, `hotfix`, `style`, `refacto`, `test`, `doc` or `chore`.
- **Branch name:** `<type>/<initials>_<WhyInPascalCase>`. Keep it up to date with `develop` by rebasing
  (recommended) or merging.
- **Merge requests** target `develop` and use the merge request template of the reference software and the
  validator. The description of a merge request is input to the Scene Description AHG at the next MPEG meeting.
- **Access:** an MPEG GitLab account is required. If you have an account but cannot access the projects, send your
  name and GitLab username to the GitLab managers (N1771 clause 5.6; roles in [governance.md](governance.md#2-roles)).
  Do not post personal data in public issues.

## 6 How this repository connects to Part 24

| Activity | Authoritative location | Shown here |
| --- | --- | --- |
| Agreed test scenarios | MPEG GitLab test-assets | Scenario issue form; per-extension status |
| Test assets and vectors | MPEG GitLab software/assets | Status per extension (from public ISO/IEC snapshots); no copies |
| Reference software | MPEG GitLab software/reference | Status per extension; public snapshot links |
| Conformance software / validator | MPEG GitLab 23090-24-gltf-validator; MPEGGroup/glTF-Validator | Status per extension; known defects |
| Carriage | MPEG GitLab 23090-24-carriage | Link only |
| Merge request status | MPEG GitLab | Not mirrored (MPEG members only) |

Repository list with responsibilities: [repositories.md](repositories.md).
