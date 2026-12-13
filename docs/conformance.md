<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Conformance, reference software, test scenarios and validator

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). The approved procedures for test
scenarios and reference software are WG 3 N1771 / MDS 26163 (2026-06-08),
summarised with the contributor workflow in [part24.md](part24.md). The MPEG 156
output list names a successor, WG 3 N1897 / MDS 26788; this page shall be
reconciled with it and with N1896 when they are issued.

## 1 ISO/IEC 23090-24

Conformance and reference software for scene description are specified in
ISO/IEC 23090-24 (project status in [projects.md](projects.md#2-projects)).

## 2 Reference software

1. Reference implementations of extensions shall be provided in the
   reference software of ISO/IEC 23090-24 (MPEG GitLab `software/reference`,
   Python package `pympegsd`; WG 3 N1771 clause 4.1) and, where applicable,
   in the conformance software and the carriage library (clause 6).
2. Delivery periods are defined in
   [extension-development.md](extension-development.md#5-delivery-obligations).
3. To fulfil the reference software obligation, it is sufficient to
   demonstrate that the reference software properly processes the agreed test
   scenario (clause 4).

## 3 Conformance

Each extension shall have conformance requirements for a Presentation Engine
supporting it, in ISO/IEC 23090-14, and conformance material in
ISO/IEC 23090-24.

## 4 Test scenarios

1. A test scenario shall contain at least one scene description file in glTF
   textual format that uses the extension.
2. It should use one of the available test assets.
3. It shall indicate dependencies on other extensions.
4. The expected behaviour shall be described so that a run of the reference
   software can be checked against it.

Example (from N1835, name corrected to the normative `MPEG_texture_video`):
a scenario for video textures extends the "conferenceroom" glTF asset with
`MPEG_texture_video`, using the `bbb.mp4` asset as a video texture on a
rectangular mesh; the reference software is run with the modified scene
description and shows the video texture.

N1835 marked this procedure as "recommended, but needs final verification".
Its status shall be confirmed from N1897 / MDS 26788.

## 5 Validator

1. A validator tracking issue shall exist within one meeting of the extension
   entering a WD; positive and negative cases within two meetings
   ([extension-development.md](extension-development.md#5-delivery-obligations)).
2. Use the [implementation form](../.github/ISSUE_TEMPLATE/07-implementation.yml).
3. Upstream submission to the Khronos glTF Validator depends on an agreed
   contribution and licensing model, which is an open liaison item (see
   [liaison-history.md](liaison-history.md)). It shall be recorded as an
   external dependency, not as technical incompleteness.
4. Validator progress shall be reported at each MPEG meeting.

## 6 Repositories and assets

The repositories are listed in WG 3 N1771 clause 5.5 and, with
responsibilities and audit status, in [repositories.md](repositories.md). The
development repositories are in MPEG GitLab under
`https://git.mpeg.expert/MPEG/Systems/SceneDescription/` (MPEG account
required): test-assets (scenarios), software/assets (test assets, Git LFS),
software/reference, software/23090-24-gltf-validator,
software/23090-24-carriage, software/pipelines and
software/gltfconversiontool. Public snapshots are published with ISO/IEC
23090-24 on the [ISO site](https://standards.iso.org/iso-iec/23090/-24/).

The gitlab.com `mpeg-i/scene-description` projects listed in N1835 clause 7
(including the earlier "MPEG Trimesh" reference software) are superseded by
the N1771 locations ([known-discrepancies.md](known-discrepancies.md), KD-08).

- Access to the MPEG GitLab projects is requested from the GitLab managers
  (see [governance.md](governance.md#2-roles)) by providing the MPEG GitLab
  username. Personal data shall not be posted in public issues.
- New test assets are uploaded on a new branch of software/assets with a
  README and Git LFS ([part24.md](part24.md#3-test-assets)).
- Sample models and assets shall not be included in Khronos submissions; the
  extension README shall link to the hosted asset and a viewer
  ([khronos-submission.md](khronos-submission.md#5-edition-1-migration)).
