<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->
<!-- REUSE-IgnoreStart (quoted copyright lines are not this file's notice) -->

# Issues found in N1835 / MDS 26504

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). Findings from a review of a
plain-text extraction of WG 3 N1835 (July 2026). Clause numbers follow the
mapping in [traceability.md](traceability.md#numbering).
Each finding gives the handling in this repository. Findings may already be
resolved in N1896 / MDS 26787.

## A Structure and formatting

| # | Finding | Handling |
| --- | --- | --- |
| A1 | Large runs of empty paragraphs after clause 2, inside clause 3.2 and after clause 3.5. | Dropped. |
| A2 | Two empty level-2 headings between clause 3.5 and clause 3.6. | Dropped. |
| A3 | Clause 4.2 contains pasted level-1 headings ("Introduction", "Summary of LSs", "Key Takeaways from Call", "Collected Action Items", "Updates on Communication", "Proposal") and several empty level-1 headings, which break the clause structure. | Historical content indexed only ([liaison-history.md](liaison-history.md)). |
| A4 | Clause 4.2 "Communication prior to MPEG#154" precedes clause 4.3 "Communication prior to MPEG#152"; order is not chronological, and 4.2 contains post-MPEG#153 events. | Liaison index sorted chronologically. |
| A5 | Figure 1 "High-level workflow" was not available in the first text extraction. | Figure recovered from the source document; its content is carried as a diagram in [lifecycle.md](lifecycle.md#high-level-workflow). |
| A6 | Mixed requirement keywords: "MUST/SHOULD" in clause 5.2, "shall/should" elsewhere, and informal wording in clause 3.6 ("We also maintain a repository internally that needs to be taken care of"). | Normalized to shall/should/may. |
| A7 | Cover page location "Geneva, ES". | Not carried; to be confirmed. |

## B Cross-references

| # | Finding | Handling |
| --- | --- | --- |
| B1 | Clause 5.1 refers to reference software libraries "as documented in clause 8"; clause 8 is Coordinators. Reference software is clause 6 / ISO/IEC 23090-24. | Linked to [conformance.md](conformance.md#2-reference-software). |
| B2 | Clause 7 refers to GitLab managers "as listed in clause 10"; the document has eight clauses. | Linked to [governance.md](governance.md#2-roles). |
| B3 | Clause 7 refers to WG 3 N0782 for test assets and scenarios; MPEG#156 issued N1897 / MDS 26788 on this subject. | Reference updated; needs N1897 reconciliation. |
| B4 | LS texts in clauses 4.11 and 4.12 contain unresolved placeholders "WG03Nxxxx" and "AG03_NXXXX". | Not carried. |
| B5 | Liaison identifiers use three notations ("w24029", "MDS24029", "WG03 N1259"). | Liaison index uses MDS and N columns. |

## C Copyright and licensing

| # | Finding | Handling |
| --- | --- | --- |
| C1 | The ISO/IEC copyright notice appears twice (in the clause 3.2 template and again after it), the first instance followed by an empty list item. | Single notice in [licensing.md](licensing.md#2-isoiec-copyright-notice). |
| C2 | The N1835 notice text differs from the notice proposed in m78838. | The m78838 notice was not adopted (N1891 retains the applicable ISO/IEC notice); only the existing ISO/IEC notice is shown in licensing.md. Final procedure text to be confirmed from N1896. |
| C3 | Clause 3.2 "Applicable software or schema license" gives no rule for when such a licence is valid. | Rule added: only if verified ([licensing.md](licensing.md#3-separate-implementation-or-schema-licence)). |
| C4 | Clause 3.1 still describes the KhronosGroup/glTF vendor framework and its prefix list; superseded by KhronosGroup/glTF-Community (m78838, N1891). | Updated in [khronos-submission.md](khronos-submission.md). |

## D Deadlines and obligations

| # | Finding | Handling |
| --- | --- | --- |
| D1 | Clause 5.1 says that if example content (1 meeting) or a reference implementation (2 meetings) is not delivered, "the feature is expected to be removed". The later text in clause 5.2 requires a WG 3 decision and states "This avoids automatic removal without a recorded group decision". The two wordings conflict. | Later wording kept: no automatic removal ([extension-development.md](extension-development.md#5-delivery-obligations)). |
| D2 | The one-meeting obligation is "example content" in 5.1 but four items (example, expected behaviour, dependency information, validator tracking issue) in 5.2. | Four-item list kept. |
| D3 | The two-meeting obligation is "a reference implementation" in 5.1 but "a reference implementation or an agreed implementation path" in 5.2. | Kept with "agreed by WG 3"; needs N1896 reconciliation. |
| D4 | The deadline text has no heading and sits under "Extension Principles". | Separate section. |
| D5 | Clause 5.1 test-scenario text is marked "recommended, but needs final verification" in an approved document. | Carried with the caveat; to be confirmed from N1897. |
| D6 | Clause 3.6 stage 5 "one Khronos pull request per feature" does not match glTF-Community rules (migration in one PR; new extensions may be batched; an update PR contains one extension). | Updated in [khronos-submission.md](khronos-submission.md#8-pull-request-rules). |

## E Extension names

| # | Finding | Handling |
| --- | --- | --- |
| E1 | Clause 5.1 example uses "MPEG_video_texture"; the extension is `MPEG_texture_video` (clause 3.3, repositories). | Corrected in [conformance.md](conformance.md#4-test-scenarios). |
| E2 | `MPEG_sampler_ycbcr` (N1835 clause 3.4, KhronosGroup/glTF #2536 title, MPEGGroup/glTF branch name) vs. folder `MPEG_sampler_YCbCr` in the MPEGGroup/glTF branch. Normative spelling to be confirmed from the ISO/IEC text. | Recorded; never renamed silently. |
| E3 | `MPEG_Material_stereo` (N1835 clause 3.5) vs. `MPEG_material_stereo` (N1835 clause 4.11/4.12, KhronosGroup/glTF #2554 title, MPEGGroup/glTF branch). | To be confirmed from the Amd 1 text. |
| E4 | `MPEG_GS` (N1835) vs. pull request #2573 "Add MPEG Gaussian Splats extension"; the MPEGGroup/glTF branch `dev/MPEG_GS` contains a folder `MPEG_gaussian_splatting_transport`. | Normative name to be confirmed from the Amd 1 text. |
| E5 | `MPEG_primitive_V3C` and `MPEG_sampler_YCbCr` contain uppercase letters, contrary to clause 5.2 ("lowercase snake-case") and to the glTF-Community folder rule. | Exception or WG 3 decision required ([extension-development.md](extension-development.md#23-existing-names-that-do-not-follow-the-lowercase-rule)). |

## F Stale statuses and lists

| # | Finding | Handling |
| --- | --- | --- |
| F1 | Clause 2 statuses are as of July 2026 (e.g. 23090-14 Amd 1 "ISO process ongoing", 23090-24 Amd 2 WD). | Sources named; MPEG#156 outputs added ([projects.md](projects.md#2-projects)). |
| F2 | Clause 2 links a status summary in a personal namespace on MPEG GitLab. | Not carried; register is the status source. |
| F3 | Clause 3.4 records MPEG_anchor's second-edition submission as obsoleted, and clause 3.5 records "Update to MPEG_anchor" via #2575 — the same item in two lists. | Single register entry per extension. |
| F4 | MPEG_interactivity is tracked through #2503 for both the second edition and the Amd 1 update; one PR represents two ISO stages. | Register records edition per PR. |
| F5 | An Amd 2 work item is listed under the Amd 1 heading. | Amd 2 content is not listed until it is eligible for publication ([projects.md](projects.md#34-isoiec-23090-14-2nd-edition-amd-2), [publication](publication.md)). |
| F6 | Clauses 3.3–3.5 contain editing instructions ("Mark the following as adopted…", "Record:") instead of statements. | Rewritten as lists. |
| F7 | Clause 3.1 cites a prefix update request (KhronosGroup/glTF #2247), while glTF-Community `LEGACY_PREFIXES.md` cites #1754 as the MPEG prefix request. | #1754 used for prefix registration; #2247 status to be confirmed. |
| F8 | Clause 8 "Coordinators for Efforts until MPEG#156" has expired and lists personal e-mail addresses; one entry has no contact. | Roles only ([governance.md](governance.md)); holders to be confirmed from N1896. |
| F9 | The MPEG#153 LS text lists MPEG_anchor twice and omits MPEG_lighting while stating "nine pull requests". | Historical; not carried. |

## G Process wording

| # | Finding | Handling |
| --- | --- | --- |
| G1 | Clause 3.2 is titled "Proposed mandatory metadata … require:" — draft wording in an approved document. | Normative metadata template. |
| G2 | Clause 3.6 bullets ("Every feature … creates its own pull request", "It should not contradict ISO rules") duplicate and partly contradict the staged workflow that follows. | Merged into the stages. |
| G3 | Clause 3.7 does not cover CLA execution and copyright clearance as dependencies (m78838 clause 5). | Added ([khronos-submission.md](khronos-submission.md#6-cla--external-dependency)). |

## H Content not suitable for a public procedure

Clause 4.2 contains a quoted private e-mail, named action owners from an
external call, presenter assignments, and a link to a non-public spreadsheet;
the cover page and clause 8 contain personal e-mail addresses. None of this is
carried into this repository.

## R Repository observations

| # | Finding | Handling |
| --- | --- | --- |
| R1 | The project table in [README.md](../README.md) predates N1835 (e.g. 2nd edition "DIS approved for registration as FDIS"; 23090-24 Amd 1 "Timeline extended"). | Not changed by the contributor environment; [projects.md](projects.md) is maintained instead. |
| R2 | The README list of extensions omits `MPEG_haptic` and `MPEG_haptic_material`, whose folders exist in this repository. | Not changed by the contributor environment; register to list all. |
| R3 | The README carries a BSD-style licence text whose scope is not stated. | See [licensing.md](licensing.md#3-separate-implementation-or-schema-licence). |

## S Requirements from the normative cross-check (2026-12-10)

Proposed additions for the N1896 reconciliation. They are general editing and
packaging rules; they contain no ISO text.

| # | Requirement | Handling |
| --- | --- | --- |
| S1 | Every normative statement in a package, register entry or review cites the accepted source (edition, amendment, document number, date). A draft (WD/CD/DAM) is labelled as draft and never presented as a requirement. | Proposed for [extension-development.md](extension-development.md). |
| S2 | Electronic inserts (JSON schemas) are checked before FDIS/FDAM ballot: JSON syntax, metaschema, case-sensitive `$ref` resolution, property names against the semantics tables, references to existing identifiers. | Proposed; the validator in `tools/` provides the checks. |
| S3 | Every extension in Table 2 has an Annex A schema location, and every amendment keeps Table 2 and Annex A complete. | Proposed as an editing rule. |
| S4 | Every `MPEG_*` token in the ISO text is checked against Table 2 at each ballot stage. | Proposed as an editing rule. |
| S5 | A GitHub package states the normative state it implements (edition plus amendments); every amended clause is reflected in both schema and README. | Proposed; recorded per register entry. |
| S6 | The README Dependencies section and the register list every referenced MPEG, KHR or EXT extension; submissions follow dependency order. | Proposed; register field `dependencies`. |
| S7 | Draft amendment content never enters a Khronos package; edition updates of published extensions are separate single-extension update pull requests. | Proposed. |
| S8 | When an edition is withdrawn, README status lines and links are updated through a recorded update pull request. | Proposed. |
| S9 | Schema URLs in Annex A are verified against the ISO portal at publication. | Proposed. |

<!-- REUSE-IgnoreEnd -->
