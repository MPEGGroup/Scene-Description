<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Khronos registration and technical discussions

Generated 2026-12-15 by `tools/environment.py` from the public register.

MPEG extensions are glTF vendor extensions with the `MPEG_` prefix. The register follows each extension from the earlier pull requests to KhronosGroup/glTF to hosting in KhronosGroup/glTF-Community. The procedure is in [khronos-submission.md](khronos-submission.md).

## At a glance

Record: [registry/khronos.yaml](../registry/khronos.yaml), verified 2026-12-13.

- **Prefix `MPEG_`:** merged on 2026-12-11 ([KhronosGroup/glTF-Community pull request 11](https://github.com/KhronosGroup/glTF-Community/pull/11)).
- **Migrate the MPEG Scene Description (ISO/IEC 23090-14) extensions:** [pull request 14](https://github.com/KhronosGroup/glTF-Community/pull/14), open, awaiting review; nine first-edition extensions, 17 JSON schemas; 37 changed files in two commits (13c7ac0, 8f5d0ff); no normative change, and no specification or schema change in the follow-up. Checks at 8f5d0ff (2026-12-13): license/cla success, reuse-compliance-check success, Code style and file formatting success, Prefix registrations success.
    - Review comment 2026-12-12 ([comment](https://github.com/KhronosGroup/glTF-Community/pull/14#issuecomment-7651481693)), REUSE annotations (suggestion): Suggested, with two options, leaving the repository-level REUSE.toml unchanged and giving each extension directory its own REUSE.toml with paths relative to that directory, so that adding or removing an extension is adding or removing its folder. Not a formal change request. Status: addressed. Pushed 8f5d0ff from the official account (fast-forward of 13c7ac0): one REUSE.toml per extension directory, repository file restored to upstream, effective licensing of every file unchanged. Reply: https://github.com/KhronosGroup/glTF-Community/pull/14#issuecomment-7673032797
- **Migration deadline:** none in force. The 31 December 2026 date is no longer enforced and no replacement deadline has been set (Khronos coordination, December 2026). The public glTF-Community contribution guidelines (vendors/README.md) still name the date; MPEG does not plan against a fixed date. See registry/milestones.yaml.

## Guidance from Khronos

Applies to every MPEG extension. Outcomes of the coordination are recorded as outcomes, not quotes; the public Khronos text replaces them once published.

| Topic | Outcome | Status | Source | Note |
|---|---|---|---|---|
| Naming of existing identifiers | Existing MPEG naming conventions may be retained, including capitalisation after the vendor prefix (MPEG_primitive_V3C, MPEG_sampler_YCbCr). | resolved | Khronos coordination, December 2026 | Resolves the naming question only. The schema differences between the MPEG packages and the published ISO/IEC schemas of these two extensions remain open for WG 3 (see their register entries). |
| Example assets and viewers | Sample models, example assets and viewers may be hosted by MPEG outside glTF-Community and linked from the specification. | resolved | Khronos coordination, December 2026 | — |
| Screenshots in extension folders | Screenshots illustrating an extension are welcome. | resolved | Khronos coordination, December 2026 | — |
| Licensing annotations | One REUSE.toml per extension directory; vendor pull requests do not change the repository-level REUSE.toml. | under review | [link](https://github.com/KhronosGroup/glTF-Community/pull/14#issuecomment-7651481693) | Applied in KhronosGroup/glTF-Community#14 at 8f5d0ff (REUSE check passes). The contribution guidelines of glTF-Community (vendors/README.md) still describe a repository-level entry; an update was suggested in the same comment. MPEG packages follow the per-directory layout (tools/reuse_local.py, docs/khronos-submission.md). |
| References to common JSON schemas | How vendor schemas reference glTF core and shared schemas is not yet settled. | pending with Khronos | Khronos coordination, December 2026 | — |
| Validator integration | How vendor extension rules are integrated into the glTF Validator is not yet settled. | pending with Khronos | Khronos coordination, December 2026 | — |
| Legacy extension locations | Vendor-level redirects from the former KhronosGroup/glTF folders are being considered; no policy is agreed. | under discussion | Khronos coordination, December 2026 | — |

## Where the discussions are

- MPEG prefix registration: [KhronosGroup/glTF-Community pull request 11](https://github.com/KhronosGroup/glTF-Community/pull/11)
- First-edition migration: [KhronosGroup/glTF-Community pull request 14](https://github.com/KhronosGroup/glTF-Community/pull/14)
- Earlier extension pull requests: [KhronosGroup/glTF pull requests by MPEG](https://github.com/KhronosGroup/glTF/pulls?q=is%3Apr+MPEG_)
- Questions and proposals about MPEG extensions: [issues in this repository](https://github.com/MPEGGroup/Scene-Description/issues)
- glTF core questions that affect MPEG extensions: [KhronosGroup/glTF issues](https://github.com/KhronosGroup/glTF/issues)

## Status per extension

| Extension | Khronos | Earlier pull request | glTF-Community | Waiting for |
|---|---|---|---|---|
| [MPEG_accessor_timed](extensions/MPEG_accessor_timed.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_animation_timing](extensions/MPEG_animation_timing.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_audio_spatial](extensions/MPEG_audio_spatial.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_buffer_circular](extensions/MPEG_buffer_circular.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_media](extensions/MPEG_media.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_mesh_linking](extensions/MPEG_mesh_linking.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_scene_dynamic](extensions/MPEG_scene_dynamic.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_texture_video](extensions/MPEG_texture_video.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_viewport_recommended](extensions/MPEG_viewport_recommended.md) | submitted, in review | [#2203](https://github.com/KhronosGroup/glTF/pull/2203) merged | [#14](https://github.com/KhronosGroup/glTF-Community/pull/14) | — |
| [MPEG_anchor](extensions/MPEG_anchor.md) | earlier PR open | [#2575](https://github.com/KhronosGroup/glTF/pull/2575) open | `extensions/MPEG/MPEG_anchor` (not yet submitted) | coordinate/coordinates/geoCoordinate; schema file names |
| [MPEG_haptic](extensions/MPEG_haptic.md) | earlier PR open | [#2502](https://github.com/KhronosGroup/glTF/pull/2502) open | `extensions/MPEG/MPEG_haptic` (not yet submitted) | dependency declaration |
| [MPEG_haptic_material](extensions/MPEG_haptic_material.md) | earlier PR open | [#2502](https://github.com/KhronosGroup/glTF/pull/2502) open | `extensions/MPEG/MPEG_haptic_material` (not yet submitted) | unresolved $ref in MPEG_haptic_material.material.texture.schema.json (textureInfo, glTF core #2711); also in the published ISO/IEC schema |
| [MPEG_scene_interactivity](extensions/MPEG_scene_interactivity.md) | earlier PR open | [#2503](https://github.com/KhronosGroup/glTF/pull/2503) open | `extensions/MPEG/MPEG_scene_interactivity` (not yet submitted) | folder split, file names; non-normative action properties |
| [MPEG_lights_texture_based](extensions/MPEG_lights_texture_based.md) | earlier PR open | [#2576](https://github.com/KhronosGroup/glTF/pull/2576) open | `extensions/MPEG/MPEG_lights_texture_based` (not yet submitted) | shared package with entry 26 (KhronosGroup/glTF#2576): alignment decision recorded on entry 26; KHR_animation_pointer question |
| [MPEG_node_avatar](extensions/MPEG_node_avatar.md) | earlier PR open | [#2574](https://github.com/KhronosGroup/glTF/pull/2574) open | `extensions/MPEG/MPEG_node_avatar` (not yet submitted) | Edition 1 migration (KhronosGroup/glTF-Community#14) open, not merged; new-extension pull requests follow it (docs/khronos-submission.md section 3) |
| [MPEG_primitive_V3C](extensions/MPEG_primitive_V3C.md) | earlier PR open | [#2535](https://github.com/KhronosGroup/glTF/pull/2535) open | `extensions/MPEG/MPEG_primitive_V3C` (not yet submitted) | package schema differs from the published ISO/IEC schema (occupancy map property name, CAD object, atlas object version vs buffer_format, glTFid and glTFProperty references) |
| [MPEG_sampler_YCbCr](extensions/MPEG_sampler_YCbCr.md) | earlier PR open | [#2536](https://github.com/KhronosGroup/glTF/pull/2536) open | `extensions/MPEG/MPEG_sampler_YCbCr` (not yet submitted) | package schema lacks the glTFProperty base of the published ISO/IEC schema |
| [MPEG_gaussian_splatting_transport](extensions/MPEG_gaussian_splatting_transport.md) | earlier PR open | [#2573](https://github.com/KhronosGroup/glTF/pull/2573) open | `extensions/MPEG/MPEG_gaussian_splatting_transport` (not yet submitted) | reference schema form; confirmations |
| [MPEG_material_stereo](extensions/MPEG_material_stereo.md) | earlier PR open | [#2554](https://github.com/KhronosGroup/glTF/pull/2554) open | `extensions/MPEG/MPEG_material_stereo` (not yet submitted) | schema constraint (details withheld until publication) |
| [MPEG_node_mapping](extensions/MPEG_node_mapping.md) | not registered | — | `extensions/MPEG/MPEG_node_mapping` (not yet submitted) | no MPEGGroup/glTF branch, extension package or pull request; no sample asset, validator cases or implementation evidence |
| [Update to MPEG_audio_spatial (2nd edition)](extensions/update-23-MPEG_audio_spatial.md) | not registered | — | `extensions/MPEG/MPEG_audio_spatial` (not yet submitted) | 2nd-edition schema and README not on GitHub (register decisions_pending) |
| [Update to MPEG_media (2nd edition)](extensions/update-24-MPEG_media.md) | not registered | — | `extensions/MPEG/MPEG_media` (not yet submitted) | no staged 2nd-edition package (register submission_package.staging_branch null; verification.source unresolved) |
| [MPEG_node_interactivity](extensions/MPEG_node_interactivity.md) | earlier PR open | [#2503](https://github.com/KhronosGroup/glTF/pull/2503) open | `extensions/MPEG/MPEG_node_interactivity` (not yet submitted) | folder split, file names; alignment with Amd 1 (details withheld until publication) |
| [MPEG_lights_punctual](extensions/MPEG_lights_punctual.md) | earlier PR open | [#2576](https://github.com/KhronosGroup/glTF/pull/2576) open | `extensions/MPEG/MPEG_lights_punctual` (not yet submitted) | KHR_animation_pointer question; dependency declarations |
