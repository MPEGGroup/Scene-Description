<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Repository locations and responsibilities

Generated 2026-12-15 by `tools/environment.py` from [registry/repositories.yaml](../registry/repositories.yaml).

Each location keeps its own authoritative content; this page only says where things are and who is responsible. *not-audited* means the location was not accessible to the maintainers of the inventory; *partial* means facts were verified from a public ISO/IEC snapshot, not from the live repository.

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

## Audit details

| Location | Method |
|---|---|
| MPEG Systems Scene Description group | anonymous API request refused (HTTP 401); no MPEG GitLab credential available to the audit |
| MPEG-Contributions issue tracker | no MPEG GitLab credential available to the audit |
| Test scenarios | no MPEG GitLab credential available to the audit |
| Test assets (Git LFS) | live repository not accessible; ISO electronic insert assets-1.0 listed from its archive directory (folders MPEG_audio_spatial, anchor, interactivity, mesh_linking_dataset; avatar folder empty) |
| Reference software (pympegsd) | live repository not accessible; ISO electronic insert reference-v3.0 read (not executed) |
| MPEG glTF-validator (conformance software) | live repository not accessible; ISO electronic insert 23090-24-gltf-validator-1.1.1 read (not executed) |
| Carriage library (SDCarriageLibrary) | live repository not accessible; ISO electronic insert carriage-1.0 listed |
| Pipelines | no MPEG GitLab credential available to the audit |
| 3RScan and 3DSSG to glTF conversion tool | no MPEG GitLab credential available to the audit |
| MPEGGroup/Scene-Description | GitHub API; default branch main; open PR 21 (light extensions), open issues 6, 12, 25; Pages legacy build from main:/docs |
| MPEGGroup/glTF | GitHub API; branches dev/ and rel/ for MPEG_GS, MPEG_anchor, MPEG_haptic, MPEG_interactivity, MPEG_lighting, MPEG_material_stereo, MPEG_node_avatar, MPEG_primitive_V3C, MPEG_sampler_ycbcr |
| MPEGGroup/glTF-Validator | GitHub API; PR 1 "First set of MPEG extensions integrated in gltf-validator tool" open, head b1f6230 (includes the 5G-MAG review fixes), six extensions (MPEG_media, MPEG_accessor_timed, MPEG_buffer_circular, MPEG_texture_video, MPEG_primitive_V3C, MPEG_sampler_YCbCr), one review, no CI run |
| MPEGGroup/AhG-Scene-Description | GitHub API; last push 2020-01-23; open issues 1 and 2 |
| ISO/IEC 23090-14 electronic inserts | directory listing of ed-2/en and ed-2/en/amd/1 |
| ISO/IEC 23090-24 electronic inserts | directory listing of ed-1/en and ed-1/en/amd/1; archives read, not executed |
| KhronosGroup/glTF | GitHub API; PRs 2203 and 2267 merged; PRs 2502, 2503, 2535, 2536, 2554, 2573, 2574, 2575, 2576 open |
| KhronosGroup/glTF-Community | GitHub API; PR 11 (prefix registration) open; main at 98d8fc9 |
| KhronosGroup/glTF-Validator | GitHub API (fork relationship of MPEGGroup/glTF-Validator) |
| mpeg-sd.org | three public pages read; no outgoing links |
| 5G-MAG XR Media Integration (Reference Tools) | public documentation and GitHub API (see docs/implementations.md) |
