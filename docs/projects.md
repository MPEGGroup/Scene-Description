<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Projects and extension lists

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md).

## 1 Review rule

This page shall be reviewed at every MPEG meeting. Project status shall be
taken from the applicable ISO project page and from the output-document list
adopted by WG 3 (for MPEG#156: WG 3 N1891). Historical statuses shall not be
carried forward as current status. Each status shall name its source.

## 2 Projects

Status as recorded in N1835 (July 2026) unless another source is named.
Rows marked "to be confirmed" shall be updated from the named document.

| Project | Status | Source |
| --- | --- | --- |
| ISO/IEC 23090-14:2023, first edition | Published | N1835 clause 2 |
| ISO/IEC 23090-14:2025, second edition | Published | N1835 clause 2 |
| ISO/IEC 23090-14:2025/Amd 1 "Support of MPEG-I audio, scene understanding and other extensions" | DOC and FDIS issued from MPEG#154; ISO process ongoing. Current stage to be confirmed from the ISO project page. | N1835 clause 2 |
| ISO/IEC 23090-14 2nd edition/Amd 2 "Support of advanced media formats" | WD issued from MPEG#155 (N1865 / MDS 26534); WD issued from MPEG#156 as N1921 / MDS 26812 | N1835 clause 2; N1891 |
| ISO/IEC 23090-14 Technologies under Consideration | Issued from MPEG#156 as N1895 / MDS 26786 | N1891 |
| ISO/IEC 23090-24:2024 | Published | N1835 clause 2 |
| ISO/IEC 23090-24/Amd 1 | DOC and FDIS issued from MPEG#154. Current stage to be confirmed from the ISO project page. | N1835 clause 2 |
| ISO/IEC 23090-24/Amd 2 "Conformance and reference software for advanced media formats" | WD issued from MPEG#155 (N1866 / MDS 26535); WD issued from MPEG#156 as N1922 / MDS 26813 | N1835 clause 2; N1891 |

The project table in the repository [README.md](../README.md) predates N1835
and is not maintained by this procedure (see
[issues-found](issues-found.md#r-repository-observations)).

## 3 Extension lists

The authoritative per-extension status (ISO stage, Khronos state, coordinator,
conformance) is kept in the extension register (`registry/`, prepared
separately). The lists below identify membership only. Extension names are
reproduced as found in the cited source; spelling differences are listed in
[issues-found](issues-found.md#e-extension-names).

### 3.1 ISO/IEC 23090-14 first edition

Recorded in N1835 clause 3.3 as adopted by Khronos (present in
KhronosGroup/glTF `extensions/2.0/Vendor/`). These are subject to migration to
KhronosGroup/glTF-Community (see
[khronos-submission](khronos-submission.md#5-edition-1-migration)).

- MPEG_accessor_timed
- MPEG_animation_timing
- MPEG_audio_spatial
- MPEG_buffer_circular
- MPEG_media
- MPEG_mesh_linking
- MPEG_scene_dynamic
- MPEG_texture_video
- MPEG_viewport_recommended

### 3.2 ISO/IEC 23090-14 second edition

Per N1835 clause 3.4; current state to be confirmed from N1910 / MDS 26801.

| Extension (as in N1835) | KhronosGroup/glTF pull request recorded in N1835 |
| --- | --- |
| MPEG_anchor | earlier second-edition submission recorded as obsoleted by its Amd 1 update |
| MPEG_haptic, MPEG_haptic_material | #2502 |
| MPEG_interactivity | #2503 |
| MPEG_lighting | #2576 |
| MPEG_node_avatar | #2574 |
| MPEG_primitive_V3C | #2535 |
| MPEG_sampler_ycbcr | #2536 |

### 3.3 ISO/IEC 23090-14 2nd edition Amd 1

Per N1835 clause 3.5; current state to be confirmed from N1910 / MDS 26801.

| Item (as in N1835) | Recorded state |
| --- | --- |
| MPEG_GS | KhronosGroup/glTF #2573 |
| MPEG_Material_stereo | KhronosGroup/glTF #2554 |
| Update to MPEG_interactivity | tracked through #2503 |
| Update to MPEG_anchor | tracked through #2575 |

Only items eligible for publication are listed ([publication](publication.md)).

### 3.4 ISO/IEC 23090-14 2nd edition Amd 2

Amd 2 is a working draft. Its content is not listed here until it is eligible
for publication ([publication](publication.md)).

## 4 Status sources

The previous practice of a status summary in a personal repository namespace
is not carried forward. The register in `registry/` and the MPEG output
documents are the status sources.
