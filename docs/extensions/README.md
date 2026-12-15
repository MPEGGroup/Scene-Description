<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Extension catalogue

Generated 2026-12-15 by `tools/environment.py` from the public register. Each name opens the extension page: specification, schema, Khronos registration, ISO/IEC 23090-24 deliverables, implementations and known gaps.

Related views: [missing deliverables](../gaps.md) · [Khronos registration and discussions](../khronos-status.md) · [implementations, tools and demonstrations](../implementations.md)

## What each extension does

### 1st edition

| Extension | What it does | Specification | Published schema | Khronos |
|---|---|---|---|---|
| [MPEG_accessor_timed](MPEG_accessor_timed.md) | Marks an accessor as timed: the data it reads from a circular buffer can change over time. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_accessor_timed/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_animation_timing](MPEG_animation_timing.md) | Aligns glTF animations with media timelines so that animations and media can be controlled together. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_animation_timing/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_audio_spatial](MPEG_audio_spatial.md) | Adds spatial audio (audio sources, reverb and listener) to the scene or to nodes. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_audio_spatial/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_buffer_circular](MPEG_buffer_circular.md) | Describes a buffer as a circular buffer that is filled with timed data at run time. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_buffer_circular/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_media](MPEG_media.md) | Lists the media items, alternatives and tracks that other MPEG extensions reference. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_media/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_mesh_linking](MPEG_mesh_linking.md) | Links a dependent mesh to a shadow mesh so that it can be transformed and animated through it. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_mesh_linking/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_scene_dynamic](MPEG_scene_dynamic.md) | Signals that the scene description is dynamic and can be updated during presentation. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_scene_dynamic/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_texture_video](MPEG_texture_video.md) | Links a texture to a media track listed in MPEG_media through a timed accessor (video texture). | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_texture_video/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |
| [MPEG_viewport_recommended](MPEG_viewport_recommended.md) | Links a camera to timed recommended-viewport information. | ISO/IEC 23090-14:2023 (withdrawn 2025-11-07); carried in ISO/IEC 23090-14:2025 | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_viewport_recommended/) | submitted, in review ([glTF-Community #14](https://github.com/KhronosGroup/glTF-Community/pull/14)) |

### 2nd edition

| Extension | What it does | Specification | Published schema | Khronos |
|---|---|---|---|---|
| [MPEG_haptic](MPEG_haptic.md) | Adds haptic media and haptic objects to the scene. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_haptic/) | earlier PR open ([#2502](https://github.com/KhronosGroup/glTF/pull/2502)) |
| [MPEG_haptic_material](MPEG_haptic_material.md) | Adds haptic properties to materials. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_haptic_material/) | earlier PR open ([#2502](https://github.com/KhronosGroup/glTF/pull/2502)) |
| [MPEG_lights_texture_based](MPEG_lights_texture_based.md) | Adds texture-based lights. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_lighting/) | earlier PR open ([#2576](https://github.com/KhronosGroup/glTF/pull/2576)) |
| [MPEG_node_avatar](MPEG_node_avatar.md) | Identifies a node hierarchy as an avatar and maps it to a reference avatar model. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_node_avatar/) | earlier PR open ([#2574](https://github.com/KhronosGroup/glTF/pull/2574)) |
| [MPEG_primitive_V3C](MPEG_primitive_V3C.md) | Carries V3C (visual volumetric video-based coding) content as mesh primitives. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_primitive_V3C/) | earlier PR open ([#2535](https://github.com/KhronosGroup/glTF/pull/2535)) |
| [MPEG_sampler_YCbCr](MPEG_sampler_YCbCr.md) | Adds YCbCr sampler conversion information for textures. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_sampler_YCbCr/) | earlier PR open ([#2536](https://github.com/KhronosGroup/glTF/pull/2536)) |
| [Update to MPEG_audio_spatial (2nd edition)](update-23-MPEG_audio_spatial.md) | Second-edition revision of MPEG_audio_spatial, to be submitted as a single-extension update. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_audio_spatial/) | not registered |
| [Update to MPEG_media (2nd edition)](update-24-MPEG_media.md) | Second-edition revision of MPEG_media, to be submitted as a single-extension update. | ISO/IEC 23090-14:2025 (2nd edition) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_media/) | not registered |
| [MPEG_lights_punctual](MPEG_lights_punctual.md) | Extends KHR_lights_punctual for MPEG scene lighting. | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_lighting/); [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2576](https://github.com/KhronosGroup/glTF/pull/2576)) |

### 2nd edition + Amd 1

| Extension | What it does | Specification | Published schema | Khronos |
|---|---|---|---|---|
| [MPEG_anchor](MPEG_anchor.md) | Anchors nodes or the scene to trackables in the real world for augmented reality. | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_anchor/); [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2575](https://github.com/KhronosGroup/glTF/pull/2575)) |
| [MPEG_scene_interactivity](MPEG_scene_interactivity.md) | Defines scene-level interactivity: behaviours composed of triggers and actions. | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_interactivity/); [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2503](https://github.com/KhronosGroup/glTF/pull/2503)) |
| [MPEG_gaussian_splatting_transport](MPEG_gaussian_splatting_transport.md) | Adds transport and streaming capabilities to KHR_gaussian_splatting. | ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2573](https://github.com/KhronosGroup/glTF/pull/2573)) |
| [MPEG_material_stereo](MPEG_material_stereo.md) | Adds stereoscopic material support. | ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2554](https://github.com/KhronosGroup/glTF/pull/2554)) |
| [MPEG_node_mapping](MPEG_node_mapping.md) | Maps glTF nodes for the integration of MPEG-I audio. | ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | not registered |
| [MPEG_node_interactivity](MPEG_node_interactivity.md) | Defines node-level interactivity that complements MPEG_scene_interactivity. | ISO/IEC 23090-14:2025 (2nd edition); ISO/IEC 23090-14:2025/Amd 1 (FDAM) | [ISO/IEC ed-2](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/MPEG_interactivity/); [ISO/IEC amd/1](https://standards.iso.org/iso-iec/23090/-14/ed-2/en/amd/1/schemas/) | earlier PR open ([#2503](https://github.com/KhronosGroup/glTF/pull/2503)) |

## Deliverable status

| Extension | Edition | ISO stage | Khronos | Example | Reference SW | Validator | Test assets | External impl. |
|---|---|---|---|---|---|---|---|---|
| [MPEG_accessor_timed](MPEG_accessor_timed.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_animation_timing](MPEG_animation_timing.md) | 1st edition | published | submitted | verified | not found | verified | not found | verified |
| [MPEG_audio_spatial](MPEG_audio_spatial.md) | 1st edition | published | submitted | verified | verified | not found | verified | verified |
| [MPEG_buffer_circular](MPEG_buffer_circular.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_media](MPEG_media.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_mesh_linking](MPEG_mesh_linking.md) | 1st edition | published | submitted | verified | claimed, not verified | verified | verified | verified |
| [MPEG_scene_dynamic](MPEG_scene_dynamic.md) | 1st edition | published | submitted | verified | not found | not found | not found | verified |
| [MPEG_texture_video](MPEG_texture_video.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_viewport_recommended](MPEG_viewport_recommended.md) | 1st edition | published | submitted | verified | verified | verified | not found | verified |
| [MPEG_anchor](MPEG_anchor.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | verified | verified | verified |
| [MPEG_haptic](MPEG_haptic.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | verified | not found | not found | verified |
| [MPEG_haptic_material](MPEG_haptic_material.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | verified | not found | not found | verified |
| [MPEG_scene_interactivity](MPEG_scene_interactivity.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | not found | verified | verified |
| [MPEG_lights_texture_based](MPEG_lights_texture_based.md) | 2nd edition | published 2025-11-07 | legacy-open | not found | not found | verified | not found | verified |
| [MPEG_node_avatar](MPEG_node_avatar.md) | 2nd edition | published 2025-11-07 | legacy-open | claimed, not verified | verified | not found | not found | verified |
| [MPEG_primitive_V3C](MPEG_primitive_V3C.md) | 2nd edition | published 2025-11-07 | legacy-open | verified | verified | verified | not found | verified |
| [MPEG_sampler_YCbCr](MPEG_sampler_YCbCr.md) | 2nd edition | published 2025-11-07 | legacy-open | verified | verified | in review | not found | verified |
| [MPEG_gaussian_splatting_transport](MPEG_gaussian_splatting_transport.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | not found | not found | unknown |
| [MPEG_material_stereo](MPEG_material_stereo.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | not found | not found | unknown |
| [MPEG_node_mapping](MPEG_node_mapping.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | none | not found | not found | not found | not found | unknown |
| [Update to MPEG_audio_spatial (2nd edition)](update-23-MPEG_audio_spatial.md) | 2nd edition | published 2025-11-07 | none | verified | verified | not found | not found | unknown |
| [Update to MPEG_media (2nd edition)](update-24-MPEG_media.md) | 2nd edition | published 2025-11-07 | none | verified | verified | verified | not found | unknown |
| [MPEG_node_interactivity](MPEG_node_interactivity.md) | 2nd edition + Amd 1 | 60.00 under publication since 2026-11-18 | legacy-open | not found | verified | not found | verified | verified |
| [MPEG_lights_punctual](MPEG_lights_punctual.md) | 2nd edition | 60.00 under publication since 2026-11-18 | legacy-open | not found | not found | verified | not found | verified |
