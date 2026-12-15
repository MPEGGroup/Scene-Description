<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Ecosystem: how the public resources fit together

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Several public resources cover MPEG-I Scene Description. Each has its own role. This repository links to them and
does not copy them. Facts below were checked on 2026-12-11; implementation status per extension is in
[implementations.md](implementations.md).

## Roles

| Resource | Role | Authoritative for | Not authoritative for |
| --- | --- | --- | --- |
| ISO/IEC 23090-14 and 23090-24 | The standards and their published electronic inserts | Normative text, schemas, reference and conformance software snapshots | — |
| MPEG GitLab (MPEG members) | Development of the Part 24 software, test scenarios and assets; contribution tracking | Live development state | Public information |
| **MPEGGroup/Scene-Description** (this repository) | Contributor entry point: register, workflow, navigation, public extension packages | Public register and procedures, once adopted by WG 3 | Normative content; software |
| KhronosGroup/glTF-Community | Hosting of registered vendor extension packages | Registered package location | ISO/IEC text |
| [mpeg-sd.org](https://mpeg-sd.org/) | Informative tutorial: architecture, dynamic scenes, extension examples | — (informative) | Status, edition, register |
| [5G-MAG Reference Tools](https://5g-mag.github.io/Getting-Started/pages/xr-media-integration-in-5g/) | Open-source implementations, authoring tools, reference scenes and demonstrations | Their own software | MPEG reference software or conformance |

## mpeg-sd.org

An independent, informative site maintained outside this repository. It has three pages: an architecture overview
(Presentation Engine and Media Access Function), dynamic scenes (scene updates) and an extensions introduction with
two examples. It gives no edition or project status and has no outgoing links.

Proposed complementary roles (subject to the site maintainer's agreement):

- mpeg-sd.org stays the tutorial and showcase entry for newcomers;
- this repository is the authoritative place for status, the extension register, the contribution workflow and the
  links to Part 24 software and tests.

Proposed cross-links:

| From | To |
| --- | --- |
| This README, Introduction | mpeg-sd.org home page (done in this repository) |
| Extension pages of `MPEG_scene_dynamic`, `MPEG_texture_video`, `MPEG_audio_spatial` | the matching mpeg-sd.org pages (when agreed) |
| mpeg-sd.org Extensions page | this repository's extension register (proposal to the site maintainer) |
| mpeg-sd.org footer | edition status in this README, section 2 (proposal to the site maintainer) |

## 5G-MAG Reference Tools

5G-MAG maintains open-source tools that implement MPEG-I Scene Description:

| Component | Repository | Kind | Public state (2026-12-11) |
| --- | --- | --- | --- |
| Blender exporter | [rt-xr-blender-exporter](https://github.com/5G-MAG/rt-xr-blender-exporter) | Authoring tool | Release v1.1.0 (2025-04-16) |
| Reference scenes | [rt-xr-content](https://github.com/5G-MAG/rt-xr-content) | Content | PRs 41 and 47 merged (scenes aligned with the 2nd edition draft; timed accessor scenes) |
| glTFast-based parser | [rt-xr-gITFast](https://github.com/5G-MAG/rt-xr-gITFast) | Implementation | PR 16 merged (extension and interactivity fixes) |
| Media Access Function | [rt-xr-maf-native](https://github.com/5G-MAG/rt-xr-maf-native) | Implementation | PR 33 merged (timed metadata tracks); tag 7 (2026-12-04) |
| Unity player (Windows, Android) | [rt-xr-unity-player](https://github.com/5G-MAG/rt-xr-unity-player) | Implementation, demonstration | PR 126 merged (XR Scene Player); pre-release v1.2.0-rc1 (2026-12-07) |
| MAF Unity plugin | [rt-xr-maf-plugin](https://github.com/5G-MAG/rt-xr-maf-plugin) | Implementation | Archived (2024-12-06) |
| Scene validator | rt-xr-content PR 45 | External validator | Closed without merge (2026-10-24); follow-up in [5G-MAG/glTF-Validator PR 9](https://github.com/5G-MAG/glTF-Validator/pull/9), open |

How this evidence is used here:

- It is recorded per extension as **external implementation experience**, with version, the specification edition
  it claims and the date it was checked. It never counts as MPEG reference software or as proof of conformance.
- The 5G-MAG coverage matrix is a starting point. Each entry is checked against code where possible. Entries are
  *verified* (handling seen in code at a pinned commit or release), *in review* (open pull request), *claimed, not
  verified* (documentation only) or *not found* (absent from every branch).
- Several 5G-MAG components cite the 2024 draft of the 2nd edition; the published edition is ISO/IEC 23090-14:2025.
  Naming differences in the 5G-MAG documentation are listed in [known-discrepancies.md](known-discrepancies.md).
- Reference scenes and validation rules can become inputs to ISO/IEC 23090-24. They become
  MPEG test assets or conformance software only through an MPEG input contribution, under the Part 24 procedures
  and with their licensing clarified ([part24.md](part24.md)).

Only public repositories are used as evidence.
