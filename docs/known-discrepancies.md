<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Known discrepancies

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3. Checked 2026-12-11.

These are public discrepancies between the standard, published software, this repository and external
implementations. Each one has a proposed resolution and a responsible role.

- Normative questions are **not** corrected here. They need a WG 3 decision (or an ISO/IEC maintenance action), and
  the ISO/IEC text prevails.
- External resources are changed only by their maintainers. Reporting to them needs the BoG chair's agreement.

Report a new discrepancy with the issue form **Normative discrepancy** or **Technical defect**.

Type: *editorial* (wording, names in documentation), *technical* (software or schema defect without a change of
normative meaning), *normative* (needs a decision on the normative text).

| ID | Discrepancy | Sources | Proposed resolution | Responsible | Type |
| --- | --- | --- | --- | --- | --- |
| KD-01 | The published conformance software registers the YCbCr sampler extension as `MPEG_sampler_YCbrCr`, so documents using `MPEG_sampler_YCbCr` are not validated against its rules | ISO/IEC 23090-24 Amd 1 electronic insert, validator 1.1.1 `mpeg_sampler_ycbcr.dart`; ISO/IEC 23090-14:2025 | Fix the identifier in the MPEG GitLab validator; add a unit test with the normative name; treat it as a Part 24 corrigendum or the next amendment | Part 24 editors | technical |
| KD-02 | The reference software README lists extensions by informal names (`MPEG_video_texture`, `MPEG_circular_buffer`, `MPEG_timed_accessor`, `MPEG_spatial_audio`, `MPEG_recommended_viewport`). The code also defines an extra identifier `MPEG_material_haptic` and has the misspelling `MPEG_primtive_V3C` in an error message | ISO/IEC 23090-24 Amd 1 electronic insert, reference-v3.0 | Use the normative identifiers in the README and messages; check whether `MPEG_material_haptic` is a leftover alias and remove it if so | Part 24 editors | editorial (README); technical (alias) |
| KD-03 | `MPEG_lights_texture_based.schema.json` is empty (0 bytes) in this repository and in the ISO/IEC 23090-14:2025 electronic insert (`ed-2/en/MPEG_lighting/schema/`); the ISO/IEC 23090-14:2025/Amd 1 electronic insert has a complete schema | This repository; ISO Standards Maintenance Portal (ed-2 and ed-2/amd/1) | Replace the file in this repository with the published Amd 1 schema in a reviewed pull request (open item on register entry 13); inform ISO/IEC through the Part 14 editor that the 2nd-edition insert file is empty | Extension coordinator (lighting); Part 14 editor | technical |
| KD-04 | Interactivity schemas in this repository reference `MPEG_scene_interactivity.hapticActionNode.schema.json` and `MPEG_scene_interactivity.hapticActionMedia.schema.json`, but the files are named `MPEG_interactivity.*` | `MPEG_interactivity/schema/` in this repository | Align the references with the file names of the published package; check the result against the ISO/IEC schemas | Extension coordinator (interactivity) | technical |
| KD-05 | The `MPEG_anchor` README describes a property `coordinates`, while the schema defines `coordinate` and requires `geoCoordinate` | `MPEG_anchor/README.md` and `MPEG_anchor/schema/MPEG_anchor.trackable.schema.json` in this repository | Compare both with the ISO/IEC 23090-14 text and correct the one that deviates; not changed until confirmed | Extension coordinator (anchor); WG 3 if the ISO/IEC text is ambiguous | normative (until the text is checked) |
| KD-06 | An external validator reports that the `MPEG_viewport_recommended` schema requires a `viewports` array, while the text describes the viewport structure differently | 5G-MAG validator (rt-xr-content PR 45, closed); `MPEG_viewport_recommended/schema/` | Check against the ISO/IEC 23090-14:2025 table; record the result in the register | Extension coordinator; register maintainer | normative (unverified) |
| KD-07 | WG 3 N1771 writes `MPEG_video_texture` in its test scenario example; the normative identifier is `MPEG_texture_video` | WG 3 N1771 clause 3.1; ISO/IEC 23090-14 | Correct in the successor document (N1897) | Part 24 procedure editor | editorial |
| KD-08 | WG 3 N1835 lists gitlab.com `mpeg-i/scene-description` projects (including "MPEG Trimesh" reference software). WG 3 N1771 (approved 2026-06) lists the MPEG GitLab projects under `git.mpeg.expert/MPEG/Systems/SceneDescription`. The gitlab.com group is not publicly visible | WG 3 N1835 clause 7; WG 3 N1771 clause 5.5; this repository's earlier conformance page | Use the N1771 locations (done in [conformance.md](conformance.md) and [repositories.md](repositories.md)); N1896 to point to N1771 / N1897 | Procedure editor | editorial |
| KD-09 | 5G-MAG documentation uses `MPEG_accessor_timer`, `MPEG_avatar` and `MPEG_light_punctual`, and lists `MPEG_node_interactivity.type` as an extension; the code uses the normative identifiers | 5G-MAG Getting-Started XR scope page; 5G-MAG code | Suggest to 5G-MAG to use `MPEG_accessor_timed`, `MPEG_node_avatar`, `MPEG_lights_punctual`, and to treat `type` as a property | BoG chair (liaison, when agreed) | editorial (external) |
| KD-10 | 5G-MAG components cite ISO/IEC 23090-14:2024(E), the 2nd edition draft, or the 2023 edition; the published edition is ISO/IEC 23090-14:2025 | 5G-MAG pull requests and code comments; ISO/IEC 23090-14:2025 | Suggest re-baselining clause references against the 2025 text and Amd 1 | BoG chair (liaison, when agreed) | editorial (external) |
| KD-11 | The 5G-MAG scene validator proposed in rt-xr-content PR 45 is not available: that pull request was closed without merge on 2026-10-24 | GitHub | Record the current state at MPEG 157; the follow-up is 5G-MAG/glTF-Validator PR 9 | Contribution authors | editorial |
| KD-12 | The MPEG glTF-validator stores extensions in lower-case directories (`MPEG_primitive_v3c`, `MPEG_sampler_ycbcr`). The registered identifiers in its code are the normative ones, except KD-01 | MPEGGroup/glTF-Validator PR 1; validator 1.1.1 | Optional: align directory names with the identifiers | Validator contributors | editorial |
| KD-13 | The N1896 editor's draft says the ISO process of ISO/IEC 23090-24/Amd 1 is ongoing; the Amd 1 electronic inserts have been on the ISO site since 2026-07-02 | WG 3 N1896 editor's draft clause 2; ISO Standards Maintenance Portal | Confirm the stage from ISO project 87584 and update clause 2 and this README | Procedure editor | editorial |
| KD-14 | WG 3 N1771 mixes automatic and typed clause numbers. As rendered, clause 5 has 5.3 Merge request template, 5.4 Scenarios, 5.5 Summary logistics and 5.6 Coordinators, but the note in clause 2.2 refers to "clause 5.4" for the test asset coordinators | WG 3 N1771 (MDS 26163) | This repository cites the rendered numbers (5.5 for the repository table and asset upload, 5.6 for coordinators). N1897 to use automatic numbering and fix the cross-reference | Part 24 procedure editor | editorial |
