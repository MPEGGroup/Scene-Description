# MPEG-I Scene Description

This is the public entry point for **ISO/IEC 23090-14** (Scene Description) and **ISO/IEC 23090-24** (Conformance
and reference software for Scene Description). Both are developed by ISO/IEC JTC 1/SC 29/WG 3 (MPEG Systems).

> **Public entry point.** The MPEG-I Scene Description ad hoc group agreed on 14 December 2026 to deploy this
> page and the contributor environment it links to as the public entry point for Part 14 and Part 24. It is
> updated iteratively. The procedures it describes (issue forms, lifecycle, review gates) are proposals to WG 3
> and are not yet adopted. Until WG 3 adopts them, the MPEG output documents remain authoritative:
>
> - for Part 14 procedures, WG 3 N1835 (to be replaced by N1896);
> - for test scenarios and reference software, WG 3 N1771.
>
> The ISO/IEC text is always authoritative for normative content. Status entries marked *claimed*, *unknown* or
> *in review* are not verified. This website is informational: an extension listed here, or the stage shown for it,
> does not make it eligible for publication or for Khronos submission. That is decided by WG 3 and recorded through
> the publication and submission gates. Stages recorded as *grandfathered* wait for a WG 3 decision reference. This repository links to MPEG GitLab, ISO/IEC, Khronos and external locations; it
> does not copy their content.

## Start here

| I want to | Go to |
| --- | --- |
| Ask a question, give feedback or report an issue (open now, no MPEG membership needed) | [Issues and feedback](docs/feedback.md): the right form for each case; every extension page has its own links |
| Understand what MPEG-I Scene Description is | [Introduction](#1-introduction) |
| Find an extension: what it does, its specification and schema | [Extension catalogue](docs/extensions/README.md), then the extension's own page |
| Find software, validators, examples, test content and demonstrations | [Implementations, tools and demonstrations](#implementations-tools-and-demonstrations) |
| Propose a new extension | [How to contribute an extension](#4-how-to-contribute-an-extension) |
| See which examples, reference software, validator rules and test assets are missing | [Missing deliverables](docs/gaps.md) |
| Follow Khronos registration and the technical discussions | [Khronos registration and discussions](docs/khronos-status.md) |
| Prepare my extension for Khronos (extension coordinators): what is prepared, what to change, how to test and request review | [Extension owners](docs/contributors.md) |
| Propose a test scenario or contribute test assets | [Test scenarios and assets](#7-test-scenarios-and-assets) |
| Report implementation evidence or a gap | Issue form [Implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml) |
| Report a discrepancy between the standard, a schema and this repository | Issue form [Normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml); [docs/known-discrepancies.md](docs/known-discrepancies.md) |
| Find where a repository is and who is responsible for it | [Repository locations and responsibilities](#10-repository-locations-and-responsibilities) |
| Operate the register and automation (maintainers, chairs) | [docs/operations.md](docs/operations.md), [docs/automation.md](docs/automation.md) |

## 1 Introduction

MPEG-I Scene Description extends **Khronos glTF 2.0** (ISO/IEC 12113) with timed and immersive media:

- A scene references media through `MPEG_media`: video, audio, point clouds, volumetric video, haptics and
  others.
- The scene binds that media to textures, accessors and audio sources, and can be updated over time.

The architecture has two parts:

- a **Presentation Engine**, which parses and renders the scene;
- a **Media Access Function (MAF)**, which fetches, decodes and formats the media and hands it over through
  buffers.

Later editions add AR anchoring, interactivity, avatars, haptics, lighting, V3C volumetric content, YCbCr textures,
Gaussian splats and stereo materials. Each feature is a glTF vendor extension with the `MPEG_` prefix.

- Overview by MPEG: [White paper on MPEG-I Scene Description](https://www.mpeg.org/wp-content/uploads/mpeg_meetings/140_Mainz/w22138.zip)
  (WG 3, MPEG 140) and the [MPEG-I Part 14 page](https://www.mpeg.org/standards/MPEG-I/14/) with the public output
  documents
- Tutorial introduction on an informative, independent site: [mpeg-sd.org](https://mpeg-sd.org/)
- How glTF 2.0 extensions work: [glTF 2.0 specification](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/README.md#specifying-extensions)

## 2 Current specifications and projects

| Project | Status | Public material |
| --- | --- | --- |
| ISO/IEC 23090-14:2023 (1st edition) | Published; withdrawn 2025-11-07, content carried into the 2nd edition | [ISO 80900](https://www.iso.org/standard/80900.html) |
| ISO/IEC 23090-14:2025 (2nd edition) | Published 2025-11-07 | [ISO 90191](https://www.iso.org/standard/90191.html); [schemas and examples](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) |
| ISO/IEC 23090-14:2025/Amd 1 (MPEG-I audio, scene understanding and other extensions) | Under publication (stage 60.00 since 2026-11-18) | [ISO 90213](https://www.iso.org/standard/90213.html); [Amd 1 schemas](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/) |
| ISO/IEC 23090-14 2nd edition/Amd 2 (advanced media formats) | Working draft (WG 3 N1921, MPEG 156) | MPEG members only |
| ISO/IEC 23090-24:2024 (conformance and reference software) | Published | [ISO 83696](https://www.iso.org/standard/83696.html); [software and assets](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) |
| ISO/IEC 23090-24/Amd 1 | FDIS issued from MPEG 154; public electronic inserts posted 2026-07-02; ISO stage to be confirmed | [ISO 87584](https://www.iso.org/standard/87584.html); [software and assets](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) |
| ISO/IEC 23090-24/Amd 2 | Working draft (WG 3 N1922, MPEG 156) | MPEG members only |

Sources: ISO project pages and the WG 3 output list of MPEG 156 (WG 3 N1891). This status is to be reviewed at
every MPEG meeting (proposed). Links to MPEG output documents work for MPEG members only.

## 3 MPEG extension register

The table has one row per normative extension identifier. What each extension does, and where its specification
and schema are, is in the [extension catalogue](docs/extensions/README.md); missing deliverables are collected in
[docs/gaps.md](docs/gaps.md).

- **Example, Reference SW, Validator, Test assets:** the deliverables WG 3 N1771 requires for every extension.
  Only ISO/IEC deliverables and MPEG repositories count. For reference software and validator, *verified* means
  that handling of the identifier was seen in the code of the public snapshot; validator unit tests and the
  processing of the agreed test scenario are not assessed.
- **External impl.:** independent implementation experience, for example from the 5G-MAG Reference Tools.

Status values:

- *verified*: seen in a public artifact at a stated version;
- *in review*: an open pull request;
- *claimed, not verified*: stated in documentation only;
- *not found*: checked and absent;
- *unknown*: no accessible source, or the source has not been analysed yet, such as the live MPEG GitLab or the
  1st-edition asset snapshot.

<!-- BEGIN GENERATED REGISTER (tools/environment.py; do not edit) -->
Generated 2026-12-15 from the public register and [registry/implementations.yaml](registry/implementations.yaml). Each name opens the extension view. Full lifecycle dashboard: [docs/dashboard.md](docs/dashboard.md); interactive view: [site/](site/index.html).

| Extension | Edition | ISO stage | Khronos | Example | Reference SW | Validator | Test assets | External impl. |
|---|---|---|---|---|---|---|---|---|
| [MPEG_accessor_timed](docs/extensions/MPEG_accessor_timed.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_animation_timing](docs/extensions/MPEG_animation_timing.md) | 1st edition | published | submitted | verified | not found | verified | not found | verified |
| [MPEG_audio_spatial](docs/extensions/MPEG_audio_spatial.md) | 1st edition | published | submitted | verified | verified | not found | verified | verified |
| [MPEG_buffer_circular](docs/extensions/MPEG_buffer_circular.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_media](docs/extensions/MPEG_media.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_mesh_linking](docs/extensions/MPEG_mesh_linking.md) | 1st edition | published | submitted | verified | claimed, not verified | verified | verified | verified |
| [MPEG_scene_dynamic](docs/extensions/MPEG_scene_dynamic.md) | 1st edition | published | submitted | verified | not found | not found | not found | verified |
| [MPEG_texture_video](docs/extensions/MPEG_texture_video.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_viewport_recommended](docs/extensions/MPEG_viewport_recommended.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_anchor](docs/extensions/MPEG_anchor.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | verified | verified | verified |
| [MPEG_haptic](docs/extensions/MPEG_haptic.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | verified | not found | not found | verified |
| [MPEG_haptic_material](docs/extensions/MPEG_haptic_material.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | verified | not found | not found | verified |
| [MPEG_scene_interactivity](docs/extensions/MPEG_scene_interactivity.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | not found | verified | verified |
| [MPEG_lights_texture_based](docs/extensions/MPEG_lights_texture_based.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | not found | verified | not found | verified |
| [MPEG_node_avatar](docs/extensions/MPEG_node_avatar.md) | 2nd edition | published 2025-11-07 | legacy-open | claimed, not verified | verified | not found | not found | verified |
| [MPEG_primitive_V3C](docs/extensions/MPEG_primitive_V3C.md) | 2nd edition | published 2025-11-07 | legacy-open | verified | verified | verified | not found | verified |
| [MPEG_sampler_YCbCr](docs/extensions/MPEG_sampler_YCbCr.md) | 2nd edition | published 2025-11-07 | legacy-open | verified | verified | in review | not found | verified |
| [MPEG_gaussian_splatting_transport](docs/extensions/MPEG_gaussian_splatting_transport.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | not found | not found | unknown |
| [MPEG_material_stereo](docs/extensions/MPEG_material_stereo.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | not found | not found | unknown |
| [MPEG_node_mapping](docs/extensions/MPEG_node_mapping.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | none | not found | not found | not found | not found | unknown |
| [Update to MPEG_audio_spatial (2nd edition)](docs/extensions/update-23-MPEG_audio_spatial.md) | 2nd edition | published 2025-11-07 | none | verified | verified | not found | not found | unknown |
| [Update to MPEG_media (2nd edition)](docs/extensions/update-24-MPEG_media.md) | 2nd edition | published 2025-11-07 | none | verified | verified | verified | not found | unknown |
| [MPEG_node_interactivity](docs/extensions/MPEG_node_interactivity.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | not found | verified | verified |
| [MPEG_lights_punctual](docs/extensions/MPEG_lights_punctual.md) | 2nd edition | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | verified | not found | verified |
<!-- END GENERATED REGISTER (tools/environment.py; do not edit) -->

## Implementations, tools and demonstrations

| Looking for | Where | What it is |
| --- | --- | --- |
| **MPEG reference software** (Part 24) | [MPEG GitLab: software/reference](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/reference) (MPEG account); public snapshot [reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | Python Presentation Engine with MAF pipelines: the reference implementation of ISO/IEC 23090-24 |
| **MPEG conformance software / glTF validator** (Part 24) | [MPEG GitLab: 23090-24-gltf-validator](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-gltf-validator) (MPEG account); public snapshot [1.1.1](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/); upstream contribution [MPEGGroup/glTF-Validator PR 1](https://github.com/MPEGGroup/glTF-Validator/pull/1) | The Khronos glTF-Validator extended with MPEG extensions |
| **Test scenarios and assets** | [MPEG GitLab: test-assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/test-assets) and [software/assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/assets) (MPEG account); public snapshot [assets-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | Agreed scenarios, test assets and test vectors |
| **Carriage library** | [MPEG GitLab: 23090-24-carriage](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-carriage) (MPEG account); public snapshot [carriage-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/) | Packaging of the carriage formats in ISOBMFF |
| **Schemas and examples** | [ISO/IEC 23090-14 electronic inserts](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/); extension folders in this repository | Published JSON schemas and example glTF |
| **5G-MAG Reference Tools** (external) | [XR Media Integration in 5G](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/); [repositories](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/repositories.html); [tutorials](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/tutorials.html) | Open-source tools: Blender exporter, reference scenes, MAF, glTFast-based parser, Unity player (Windows, Android). Implementation experience, not MPEG reference software |
| **Tutorial and overview** (external) | [mpeg-sd.org](https://mpeg-sd.org/) | Informative introduction to the architecture, dynamic scenes and extensions |
| **Per-extension evidence** | [docs/implementations.md](docs/implementations.md) and the extension pages | Which software, validators, assets and external implementations cover each extension |

How the external resources relate to this repository: [docs/ecosystem.md](docs/ecosystem.md).

<!-- BEGIN GENERATED IMPLEMENTATIONS (tools/environment.py; do not edit) -->
Generated 2026-12-15. Per-extension details: [docs/implementations.md](docs/implementations.md). Only ISO/IEC deliverables are MPEG deliverables; an MPEG repository pull request is work in review, and external experience is never reference software or proof of conformance. For reference software and validator, *verified* means that handling of the identifier was seen in the code of the public snapshot (read, not executed). Validator unit tests and the processing of the agreed test scenario are not assessed; the public validator snapshot 1.1.1 contains no unit tests.

| Kind | Provider | Implementation or resource | Version | Status | Extensions |
|---|---|---|---|---|---|
| MPEG deliverable (ISO/IEC) | ISO/IEC | [Example in the ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) | ed-2 | verified | 11 |
| MPEG deliverable (ISO/IEC) | ISO/IEC | [ISO/IEC 23090-14:2025 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/) | ed-2 | verified | 19 |
| MPEG deliverable (ISO/IEC) | ISO/IEC | [ISO/IEC 23090-14:2025/Amd 1 electronic insert](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | amd/1 | verified | 7 |
| MPEG deliverable (ISO/IEC) | ISO/IEC | [ISO/IEC 23090-24 Amd 1 assets](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | assets-1.0 | verified | 5 |
| MPEG deliverable (ISO/IEC) | ISO/IEC | [ISO/IEC 23090-24 Amd 1 glTF validator](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | 1.1.1 | verified | 11 |
| MPEG deliverable (ISO/IEC) | ISO/IEC | [ISO/IEC 23090-24 Amd 1 reference software (pympegsd)](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/) | reference-v3.0 | verified | 14 |
| MPEG repository (in review) | MPEGGroup GitHub | [MPEGGroup/glTF-Validator pull request 1](https://github.com/MPEGGroup/glTF-Validator/pull/1) | b1f6230 | in review | 6 |
| External experience | 5G-MAG | [5G-MAG/glTF-Validator fork (PR #9, branch feature/scene-validator)](https://github.com/5G-MAG/glTF-Validator/tree/c7a14ca8cfc14d6e6c2d04a8e33c04bcdbcfaafc/lib/src/ext/) | c7a14ca | in review | 6 |
| External experience | 5G-MAG | [rt-xr-blender-exporter](https://github.com/5G-MAG/rt-xr-blender-exporter/tree/8c55d7528f505c79c481ed3e084024bde68f5537/addons/io_scene_gltf2_mpeg/exp/) | 8c55d75 (main; latest release v1.1.0) | verified | 6 |
| External experience | 5G-MAG | [rt-xr-content](https://github.com/5G-MAG/rt-xr-content/tree/6c04a78a14b66f2ba544d78f3e02d81cd912a6b2/) | 6c04a78 (main) | verified | 10 |
| External experience | 5G-MAG | [rt-xr-gITFast (glTFast fork)](https://github.com/5G-MAG/rt-xr-gITFast/tree/e96e67505122ee2ad77d16d47280f0c73ee5052a/Packages/com.unity.cloud.gltfast/Runtime/Scripts/) | e96e675 (rt-xr/development) | verified | 19 |
| External experience | 5G-MAG | [rt-xr-maf-native](https://github.com/5G-MAG/rt-xr-maf-native/tree/e21d04603e682475c53fba0247e80860f0d90e51/subprojects/) | e21d046 (main; release tag '7' = 28c0125) | verified | 3 |
<!-- END GENERATED IMPLEMENTATIONS (tools/environment.py; do not edit) -->

## 4 How to contribute an extension

1. **Propose.** Open the issue form **Technology proposal**, and bring an MPEG input contribution with a test
   scenario ([template](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml)). Before that, check for overlap with Khronos
   and MPEG extensions.
2. **Develop.** The schema, semantics, processing model and conformance requirements are drafted in the MPEG
   documents: first the TuC, then the WD and CD. The extension stays in the TuC until this information is
   complete.
3. **Deliver for Part 24.** Provide example content within **one** MPEG meeting and a reference implementation
   within **two** MPEG meetings after the technology is added (WG 3 N1771 clause 3.1). Add validator rules with
   positive and negative cases, and test assets, through MPEG GitLab. Under N1771, a feature without these
   deliverables is expected to be removed, documented as a note in the draft standard; the N1896 draft proposes a
   recorded WG 3 decision instead ([docs/part24.md](docs/part24.md)).
4. **Publish and register.** After MPEG approval, the package is published here and submitted to Khronos
   glTF-Community (section 5).

- Full workflow with roles and checklists: [docs/contributor-workflow.md](docs/contributor-workflow.md)
- Part 24 procedures: [docs/part24.md](docs/part24.md)
- Package template: [templates/extension-README.md](templates/extension-README.md)

## 5 Khronos registration and maintenance

MPEG extensions are glTF **vendor extensions**. At MPEG 156, WG 3 approved submitting the MPEG extension packages
to [KhronosGroup/glTF-Community](https://github.com/KhronosGroup/glTF-Community) under the Khronos Community
Hosting CLA, keeping the ISO/IEC copyright notice (WG 3 N1891).

The order of work:

1. registration of the MPEG prefix ([glTF-Community PR 11](https://github.com/KhronosGroup/glTF-Community/pull/11));
2. migration of the 1st-edition extensions;
3. submission of the 2nd-edition and Amd 1 packages.

Earlier pull requests to KhronosGroup/glTF stay as historical references until they are disposed of. The register
shows the Khronos state of each extension; the per-extension view with links to the pull requests and
discussions is [docs/khronos-status.md](docs/khronos-status.md).

- Procedure: [docs/khronos-submission.md](docs/khronos-submission.md)
- Approval gate: [docs/submission-approval-gate.md](docs/submission-approval-gate.md)
- History: [docs/liaison-history.md](docs/liaison-history.md)

## 6 Reference software

The ISO/IEC 23090-24 reference software is developed in MPEG GitLab
([software/reference](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/reference); MPEG account
required). Published snapshots are on the [ISO site](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/).

- **Meeting the requirement.** One way, recommended by WG 3 N1771 but still subject to final verification, is to
  show that the reference software processes the agreed test scenario: a glTF document that uses the extension and
  is built on one of the available assets.
- **Carriage formats.** Supported through the Python ISOBMFF parser and the C++ carriage library.
- **How to contribute.** Open a merge request to the `develop` branch, following the commit and branch conventions
  in [docs/part24.md](docs/part24.md#5-gitlab-conventions).

## 7 Test scenarios and assets

Each extension should be backed by an agreed test scenario (WG 3 N1771 clause 2.2).

1. Propose a scenario with the issue form **Test scenario**. It follows the WG 3 N1771 template: title,
   description, required assets, current support and criteria.
2. Bring the scenario to an MPEG meeting as an input contribution.
3. Agreed scenarios are kept in [MPEG GitLab: test-assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/test-assets).
4. Upload assets to [software/assets](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/assets) on a
   new branch, with a README and Git LFS.

Restricted assets are never copied into this repository. External reference scenes, such as 5G-MAG
`rt-xr-content`, are candidate inputs; they become MPEG test assets only through a contribution.

## 8 Conformance and glTF validation

The ISO/IEC 23090-24 conformance software extends the Khronos glTF-Validator. Each extension needs validation
rules and unit tests with positive and negative sample files (WG 3 N1771 clause 2.8).

- The public snapshot 1.1.1 has rules for 11 normative identifiers, plus the YCbCr sampler under a misspelt name
  ([KD-01](docs/known-discrepancies.md)); it contains no unit tests.
- [MPEGGroup/glTF-Validator PR 1](https://github.com/MPEGGroup/glTF-Validator/pull/1) prepares an upstream
  contribution to Khronos.
- Coverage per extension: [docs/implementations.md](docs/implementations.md).
- Known defects of the published validator: [docs/known-discrepancies.md](docs/known-discrepancies.md).
- Procedure: [docs/conformance.md](docs/conformance.md).

## 9 Current activities, meetings and outstanding work

- **Khronos transition** for vendor extensions: the `MPEG` prefix is registered
  ([glTF-Community PR 11](https://github.com/KhronosGroup/glTF-Community/pull/11), merged 2026-12-11). The nine
  first-edition extensions are submitted in
  [glTF-Community PR 14](https://github.com/KhronosGroup/glTF-Community/pull/14) and are in Khronos review. No
  migration deadline is in force at present. Guidance and open questions (common schema references, validator
  integration, legacy redirects): [docs/khronos-status.md](docs/khronos-status.md).
- **Procedures:** N1896 (Part 14 procedures, MPEG 156) is being finalised by its editor. N1897 (Part 24
  procedures) is in the MPEG 156 output list. This repository is proposed as the operational complement to both.
- **Part 24:**
  - the Amd 2 working draft;
  - the validator contribution to Khronos (PR 1);
  - gaps in reference software, validator and asset coverage for the 2nd-edition and Amd 1 extensions (see the
    register).
- **External implementation work:** the 5G-MAG XR Scene Player was merged, and the player v1.2.0 release
  candidate was published on 2026-12-07 (5G-MAG repositories).
- **Meetings:** MPEG meetings and AHG calls are listed at [mpeg.org/meetings](https://www.mpeg.org/meetings/);
  milestones are tracked in [registry/milestones.yaml](registry/milestones.yaml).
- **Open items per extension:** missing deliverables are in [docs/gaps.md](docs/gaps.md); blocked reasons and the
  lifecycle state are in [docs/dashboard.md](docs/dashboard.md) and
  [docs/status/missing-evidence.md](docs/status/missing-evidence.md).

## 10 Repository locations and responsibilities

<!-- BEGIN GENERATED REPOSITORIES (tools/environment.py; do not edit) -->
Generated 2026-12-15 from [registry/repositories.yaml](registry/repositories.yaml); details and audit methods: [docs/repositories.md](docs/repositories.md).

**MPEGGroup on GitHub (public)**

| Location | Part | Role | Responsible | Audit |
|---|---|---|---|---|
| [MPEGGroup/Scene-Description](https://github.com/MPEGGroup/Scene-Description) | 23090-14, 23090-24 | Public entry point; extension packages, register, contributor workflow and navigation (this repository). | Scene Description BoG chair; register maintainers (docs/governance.md) | verified (2026-12-11) |
| [MPEGGroup/glTF](https://github.com/MPEGGroup/glTF) | 23090-14 | Fork of KhronosGroup/glTF holding draft extension packages on dev/* and rel/* branches. | Extension coordinators | verified (2026-12-11) |
| [MPEGGroup/glTF-Validator](https://github.com/MPEGGroup/glTF-Validator) | 23090-24 | Public fork of KhronosGroup/glTF-Validator for an upstream validator contribution (WG 3 N1771 clause 6.1.2). | Validator contributors; Part 24 editors | verified (2026-12-15) |
| [MPEGGroup/AhG-Scene-Description](https://github.com/MPEGGroup/AhG-Scene-Description) | 23090-14 | Legacy AHG repository (last activity 2020); two open example requests. | Scene Description BoG chair | verified (2026-12-11) |

**MPEG GitLab (MPEG account required)**

| Location | Part | Role | Responsible | Audit |
|---|---|---|---|---|
| [MPEG Systems Scene Description group](https://git.mpeg.expert/MPEG/Systems/SceneDescription/) | 23090-14, 23090-24 | Internal development group for ISO/IEC 23090-14 and ISO/IEC 23090-24 (MPEG members). | GitLab managers named in WG 3 N1771 clause 5.6 | not-audited (2026-12-11) |
| [MPEG-Contributions issue tracker](https://git.mpeg.expert/MPEG/Systems/SceneDescription/MPEG-Contributions) | 23090-14, 23090-24 | One issue per input contribution; dispositions recorded per meeting. | Scene Description BoG and AHG chairs | not-audited (2026-12-11) |
| [Test scenarios](https://git.mpeg.expert/MPEG/Systems/SceneDescription/test-assets) | 23090-24 | Agreed test scenarios (template of WG 3 N1771 clause 2.3). | Test asset coordinators (WG 3 N1771 clause 2.2 note) | not-audited (2026-12-11) |
| [Test assets (Git LFS)](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/assets) | 23090-24 | Test assets and test vectors; new assets on a new branch with a README and Git LFS. Public snapshot: [assets-main](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/), [assets-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/). | Test asset coordinators | partial (2026-12-11) |
| [Reference software (pympegsd)](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/reference) | 23090-24 | Python reference software (Presentation Engine, MAF pipelines, renderer) of ISO/IEC 23090-24. Public snapshot: [reference-v3.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/). | Part 24 editors; GitLab managers | partial (2026-12-11) |
| [MPEG glTF-validator (conformance software)](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-gltf-validator) | 23090-24 | Khronos glTF-Validator extended with MPEG extensions (Dart); unit tests per extension. Public snapshot: [1.1.1](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/amd/1/). | Part 24 editors; GitLab managers | partial (2026-12-11) |
| [Carriage library (SDCarriageLibrary)](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/23090-24-carriage) | 23090-24 | C++ library for packaging MP4 files with the carriage formats of ISO/IEC 23090-14. Public snapshot: [carriage-1.0](https://standards.iso.org/iso-iec/23090/-24/ed-1/en/). | Part 24 editors; GitLab managers | partial (2026-12-11) |
| [Pipelines](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/pipelines) | 23090-24 | Media pipelines used with the reference software. | GitLab managers | not-audited (2026-12-11) |
| [3RScan and 3DSSG to glTF conversion tool](https://git.mpeg.expert/MPEG/Systems/SceneDescription/software/gltfconversiontool) | 23090-24 | Converts large 3D scan datasets (3RScan, 3DSSG) into glTF test content. | GitLab managers | not-audited (2026-12-11) |

**ISO/IEC (public electronic inserts)**

| Location | Part | Role | Responsible | Audit |
|---|---|---|---|---|
| [ISO/IEC 23090-14 electronic inserts](https://standards.iso.org/iso-iec/23090/-14/) | 23090-14 | Public schemas and examples of the published edition and amendments. | ISO/IEC (published with the standard) | verified (2026-12-11) |
| [ISO/IEC 23090-24 electronic inserts](https://standards.iso.org/iso-iec/23090/-24/) | 23090-24 | Public snapshots of the reference software, conformance software, carriage library and assets. | ISO/IEC (published with the standard) | verified (2026-12-11) |

**Khronos (public)**

| Location | Part | Role | Responsible | Audit |
|---|---|---|---|---|
| [KhronosGroup/glTF](https://github.com/KhronosGroup/glTF) | 23090-14 | glTF 2.0 specification; legacy vendor extension folders and earlier MPEG pull requests. | Khronos glTF working group | verified (2026-12-11) |
| [KhronosGroup/glTF-Community](https://github.com/KhronosGroup/glTF-Community) | 23090-14 | Target repository for vendor and community extension packages (Community Hosting CLA). | Khronos community maintainers; MPEG designated representative (WG 3 N1891) | verified (2026-12-11) |
| [KhronosGroup/glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) | 23090-24 | Upstream glTF validator (Apache-2.0); possible destination of MPEG validator support. | Khronos validator maintainers | verified (2026-12-11) |

**External sites and implementations (informative)**

| Location | Part | Role | Responsible | Audit |
|---|---|---|---|---|
| [mpeg-sd.org](https://mpeg-sd.org/) | 23090-14 | Informative introduction to MPEG-I Scene Description (architecture, dynamic scenes, extensions); not normative. | Site maintainer (independent of this repository) | verified (2026-12-11) |
| [5G-MAG XR Media Integration (Reference Tools)](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/) | 23090-14 | Open-source authoring, content, media access, parsing and playback tools implementing MPEG-I Scene Description; external implementation experience, not MPEG reference or conformance software. | 5G-MAG Reference Tools project | verified (2026-12-11) |
<!-- END GENERATED REPOSITORIES (tools/environment.py; do not edit) -->

## Sources of truth

Each kind of information has one authoritative file. Everything else is generated from it, and CI fails when a
generated view is out of date.

| Information | Authoritative file | Generated or derived views |
| --- | --- | --- |
| Extension register (status, lifecycle, evidence, approvals) | [registry/extensions.yaml](registry/extensions.yaml) | [docs/dashboard.md](docs/dashboard.md), [docs/status/](docs/status/), [site/](site/), extension pages |
| Implementation evidence | [registry/implementations.yaml](registry/implementations.yaml) | [docs/implementations.md](docs/implementations.md), [docs/extensions/](docs/extensions/), register table above |
| Repository and site inventory | [registry/repositories.yaml](registry/repositories.yaml) | [docs/repositories.md](docs/repositories.md), section 10 above |
| Lifecycle stages, checklists, approval gates | [registry/lifecycle.yaml](registry/lifecycle.yaml) | [docs/lifecycle.md](docs/lifecycle.md) |
| Meeting milestones and deadlines | [registry/milestones.yaml](registry/milestones.yaml) | `tools/deadlines.py` reports |
| Procedure requirements and their migration from WG 3 N1835 | [registry/requirements.yaml](registry/requirements.yaml) | [docs/traceability.md](docs/traceability.md) |
| Labels, milestones, project fields and views | [.github/labels.yml](.github/labels.yml), [.github/project.yml](.github/project.yml) | `tools/bootstrap_github.py` |
| Procedures (text) | [PROCEDURES.md](PROCEDURES.md) and [docs/](docs/) | — |

Information that is not eligible for publication is never stored here ([docs/publication.md](docs/publication.md)).

### MPEG output documents

Links to MPEG output documents work for MPEG members only.

| Document Name | Output Date | Output doc# (MPEG-member only) | ISO Status | Comments |
| ----- | ----- | ----- | ----- | ----- |
| Text of ISO/IEC FDIS 23090-14 Scene Description | 2022-05-04 | [MDS21201_WG03_N00485](https://dms.mpeg.expert/doc_end_user/documents/137_OnLine/wg11/MDS21201_WG03_N00485-v2.zip) | [ISO](https://www.iso.org/standard/80900.html) | [published](https://sd.iso.org/projects/project/80900/overview) |
| Text of ISO/IEC FDIS 23090-14 2nd edition Scene description | 2024-07-09 | [MDS23831_WG03_N01221](https://dms.mpeg.expert/doc_end_user/documents/146_Rennes/wg11/MDS23831_WG03_N01221.zip) | [ISO](https://www.iso.org/standard/90191.html) | [published](https://sd.iso.org/projects/project/90191/overview) |
| WD on ISO/IEC 23090-14 2nd edition AMD 1 Support of MPEG-I immersive audio, scene understanding and other extensions (MPEG 148) | 2024-11-15 | MDS24556_WG03_N01399 ([public copy on mpeg.org](https://www.mpeg.org/wp-content/uploads/mpeg_meetings/148_Kemer/w24556.zip)) | [ISO](https://www.iso.org/standard/90213.html) | [under publication](https://sd.iso.org/projects/project/90213/overview) |
| Text of ISO/IEC IS 23090-24 Conformance and reference software for scene description | 2024-03-15 | [MDS23538_WG03_N01169](https://dms.mpeg.expert/doc_end_user/documents/145_OnLine/wg11/MDS23538_WG03_N01169.zip) | [ISO](https://www.iso.org/standard/83696.html) | [Published](https://sd.iso.org/projects/project/83696/overview) |
| Working Draft of ISO/IEC 23090-24 AMD 1 Conformance and reference software for scene description on haptics, augmented reality, avatars, interactivity, MPEG-I audio and lighting | 2024-08-28 | [MDS24166_WG03_N01320](https://dms.mpeg.expert/doc_end_user/documents/147_Sapporo/wg11/MDS24166_WG03_N01320.zip) | [ISO](https://www.iso.org/standard/87584.html) | [see ISO project page](https://sd.iso.org/projects/project/87584/overview) |

The licence text below predates the proposed procedures; the licensing of the
procedure documents and tools is described in [docs/licensing.md](docs/licensing.md).

## License

The copyright in this software is being made available under the BSD License, included below. This software may be subject to other third party and contributor rights, including patentrights, and no such rights are granted under this license.

Copyright (c) 2010-2021, ISO/IEC
All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
* Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
* Neither the name of the ISO/IEC nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
