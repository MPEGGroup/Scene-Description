<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Extension development

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). Content to be reconciled with
WG 3 N1896 / MDS 26787 when available.

## 1 Framework

1. MPEG-I Scene Description is developed as a set of extensions to Khronos
   glTF 2.0 (agreement of MPEG#128), using the glTF extension mechanism
   ([glTF 2.0 specification, "Specifying Extensions"](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/README.md#specifying-extensions)).
2. MPEG extensions are vendor extensions under the `MPEG` prefix. Hosting of
   vendor extensions is in
   [KhronosGroup/glTF-Community](https://github.com/KhronosGroup/glTF-Community);
   see [khronos-submission.md](khronos-submission.md).
3. Unless a contribution states otherwise, its proponents are taken to agree
   that the technology is developed as an MPEG vendor extension.
4. A contribution may state that its proponents are interested in the
   technology being considered as a Khronos (`KHR`) extension, without binding
   commitment. Such a statement, or its absence, shall not affect the
   processing of the contribution in WG 3.
5. Normative changes to ISO/IEC 23090-14 are made only through MPEG input
   contributions and WG 3 decisions. Issues and pull requests in this
   repository support that process; they do not replace it.

## 2 Extension principles

### 2.1 Schema principles

- If an extension adds a new top-level array (by extending the root glTF
  object), its elements should inherit all properties of
  `glTFChildOfRootProperty.schema.json`.
- Other objects introduced by an extension should inherit all properties of
  `glTFProperty.schema.json`.
- By glTF 2.0 conventions, schemas should allow additional properties.

### 2.2 Naming rules

- Names shall begin with the prefix `MPEG` followed by an underscore.
- Names shall use lowercase snake case after the prefix, e.g.
  `MPEG_materials_sand`.
- Names should be structured as `MPEG_<scope>_<feature>`, where scope is an
  existing glTF concept (e.g. mesh, texture, image) and feature describes the
  functionality added within that scope. This structure is recommended, not
  required.
- Scope should be singular (e.g. mesh, texture), except where this would be
  inconsistent with an existing Khronos extension (e.g. materials, lights).
- Before a name enters a WD, the coordinator shall check it against the
  KhronosGroup/glTF-Community folder rule `extensions/MPEG/MPEG_lowercase_name/`.

### 2.3 Existing names that do not follow the lowercase rule

Some names used for adopted or submitted MPEG extensions contain uppercase
letters after the prefix, for example `MPEG_primitive_V3C` and
`MPEG_sampler_YCbCr` (also written `MPEG_sampler_ycbcr` in N1835; see
[issues-found](issues-found.md#e-extension-names)). Such names conflict with
the KhronosGroup/glTF-Community naming convention.

- The normative name in the ISO/IEC text is authoritative. It shall not be
  renamed silently in any repository, schema, folder or pull request.
- The case shall be resolved by exactly one of:
  1. a documented exception agreed with Khronos and recorded in the register
     and in the pull request description; or
  2. a WG 3 decision to change the normative name, processed as an amendment
     or other maintenance action of ISO/IEC 23090-14, followed by
     synchronization of all repositories.
- Until resolved, the register shall flag the extension as "naming conflict —
  external dependency" (see [khronos-submission.md](khronos-submission.md#7-external-dependencies)).

## 3 Workflow stages

Each extension shall be managed as a versioned package comprising normative
text, schemas, examples, test material, validator rules and implementation
references. A feature may comprise several technically inseparable extensions;
such a feature is handled as one package.

| Stage | Name | Exit condition |
| --- | --- | --- |
| 1 | Technology under Consideration (TuC) | Information required by [clause 4](#4-required-content-of-extension-contributions) sufficiently complete; WG 3 decision to move into a WD |
| 2 | MPEG development | Schema and draft text synchronized; examples and expected behaviour present |
| 3 | MPEG approval and ISO snapshot | Immutable tag created for the ISO stage |
| 4 | Public MPEG publication | Package published in the MPEG public repository |
| 5 | Khronos submission | glTF-Community pull request recorded in the register |
| 6 | Validation and implementation | Validator rules and test cases recorded |
| 7 | Adoption and maintenance | Hosted location recorded; superseded material marked |

### Stage 1 — Technology under Consideration

1. Open an issue ([technology proposal form](../.github/ISSUE_TEMPLATE/01-technology-proposal.yml); later the [extension development form](../.github/ISSUE_TEMPLATE/02-extension-development.yml))
   and the corresponding MPEG GitLab issue.
2. WG 3 assigns an extension coordinator.
3. The proponent defines use case, scope, dependencies and relationship to
   existing Khronos and MPEG extensions, and performs the
   [overlap analysis](#6-overlap-analysis).
4. The proposal remains in the TuC document (for MPEG#156: N1895 /
   MDS 26786) until the information in clause 4 is sufficiently complete. The
   TuC shall record which information is complete and which is missing.

### Stage 2 — MPEG development

1. One development branch per feature shall be created.
2. The extension schema and normative draft shall be kept synchronized.
3. Example content and expected processing behaviour shall be added.
4. Missing software, validator or test-asset deliverables shall be recorded in
   the register.

### Stage 3 — MPEG approval and ISO snapshot

1. At each approved ISO stage (WD, CD, DIS/DAM, FDIS/FDAM, IS), an immutable
   tag shall be created in the MPEG repository holding the package.
2. The tag shall identify the edition or amendment, the ISO stage, and the
   exact normative text and schemas represented.
3. Proposed tag pattern (subject to WG 3 approval):
   `23090-14_<edition>[_amd<n>]_<stage>`, e.g. `23090-14_ed2_amd1_FDAM`.
4. Changes following a ballot shall be developed on a new branch and shall not
   alter the tagged snapshot.

### Stage 4 — Public MPEG publication

1. The approved package shall be published in the MPEG public repository
   ([MPEGGroup/glTF](https://github.com/MPEGGroup/glTF) for draft extension
   packages; this repository for procedures and register).
2. It shall include the normative-reference metadata (clause 7),
   implementation status, test-asset references and known limitations.
3. The package shall clearly distinguish MPEG-approved content from
   exploratory material.
4. Publication shall not contradict ISO rules and policies (see
   [licensing.md](licensing.md)).

### Stage 5 — Khronos submission

Specified in [khronos-submission.md](khronos-submission.md). In summary: MPEG
prefix registered; WG 3 basis recorded (N1891); ISO-tagged package prepared
with notices; pull request to KhronosGroup/glTF-Community opened by the
repository submitter; pull request recorded; legacy pull request disposition
maintained. Review comments are answered through the MPEG issue; where a
requested change affects normative behaviour, the MPEG draft is updated first.
The Khronos-hosted version and the ISO/IEC version shall not diverge without a
recorded disposition.

### Stage 6 — Validation and implementation

1. Validator rules with positive and negative test cases shall be added.
2. Validator support shall be submitted upstream only when the contribution
   and licensing model is agreed (see [conformance.md](conformance.md#5-validator)).
3. Implementation and conformance status shall be recorded in the register and
   reported at subsequent MPEG meetings.

### Stage 7 — Adoption and maintenance

1. After a Khronos-hosted pull request is merged, the register and the MPEG
   public repository shall record the hosted location.
2. Replaced MPEG submissions shall be marked as superseded with a link to the
   successor.
3. Any post-publication normative change shall be processed as an MPEG
   amendment or maintenance action before synchronization with Khronos. An
   update to a hosted extension is submitted as a single-extension pull
   request.

## 4 Required content of extension contributions

A contribution proposing an extension under this framework shall provide:

1. the scenarios the extension addresses;
2. the schema, both in the standard text and as a JSON document;
3. the semantics;
4. the processing model of the Presentation Engine;
5. the conformance requirements for a Presentation Engine supporting the
   extension;
6. dependencies on glTF 2.0 and on other extensions;
7. a commitment to the deliverables in [clause 5](#5-delivery-obligations).

As long as items 1–7 are incomplete, the extension shall remain in the TuC.

## 5 Delivery obligations

The period starts at the MPEG meeting at which the technology is first
incorporated into the applicable WD or amendment text.

**Within one MPEG meeting**, the proponent shall provide:

- at least one valid example using the extension;
- expected rendering or processing behaviour;
- extension dependency information; and
- a tracking issue for validator coverage.

**Within two MPEG meetings**, the proponent shall provide:

- a reference implementation in one of the reference software libraries of
  ISO/IEC 23090-24, or an implementation path agreed by WG 3;
- positive and negative validation cases;
- evidence that the reference software processes the agreed test scenario
  (see [conformance.md](conformance.md#4-test-scenarios)); and
- an implementation-status update.

**If a deliverable is missing:**

1. the editor shall add an explicit note to the draft text;
2. the register shall show the missing item; and
3. WG 3 shall decide whether to retain the feature, return it to the TuC,
   defer it to a later amendment, or remove it.

There is no automatic removal. A feature shall not be removed from a draft
without a recorded WG 3 decision.

Note: N1835 clause 5.1 also contains the earlier wording "the feature is
expected to be removed". The wording above follows the later N1835 text that
requires a recorded decision; see
[issues-found](issues-found.md#d-deadlines-and-obligations). To be confirmed
against N1896.

## 6 Overlap analysis

Before a new extension enters an ISO/IEC WD, the proponent shall review:
ratified Khronos extensions; Khronos extensions under development; existing
MPEG extensions; relevant 3GPP or other externally referenced extension
profiles.

The contribution shall state whether the proposed functionality:

- has no identified overlap;
- extends an existing Khronos extension;
- profiles or constrains an existing extension;
- temporarily duplicates functionality pending external alignment; or
- is intended as input toward a future Khronos extension.

Where overlap exists, the contribution shall document why a distinct MPEG
extension is needed and the intended convergence or coexistence path.

## 7 Required consistency checks

Before each MPEG output containing an extension is approved, and before each
Khronos submission, the coordinator shall verify that:

1. the extension name and its case are identical in the standard, schema,
   repositories, folder names and tests (any deviation is handled per
   [clause 2.3](#23-existing-names-that-do-not-follow-the-lowercase-rule));
2. edition and amendment references are correct;
3. Khronos dependencies are identified;
4. required and optional extension semantics agree with the normative text;
5. examples validate against the current schema;
6. reference-software and validator states are recorded;
7. superseded branches and pull requests are clearly marked;
8. the ISO/IEC copyright notice and licence information are present
   ([licensing.md](licensing.md)).

## 8 Metadata template

Each extension package shall carry the following metadata, in the package
README (see [templates/extension-README.md](../templates/extension-README.md))
and in the register. Field names are to be aligned with the register schema
in `registry/`.

| Group | Field | Notes |
| --- | --- | --- |
| Identity | Extension name | Exactly as in the ISO/IEC text |
| | Edition / amendment | e.g. 23090-14 2nd ed. Amd 1 |
| | ISO stage | TuC, WD, CD, DIS/DAM, FDIS/FDAM, IS |
| | Normative clause and table references | |
| | Extension coordinator | Role holder; no personal e-mail |
| Technical | Overview and use case | |
| | Dependencies | glTF 2.0 and other extensions |
| | JSON schema | Path |
| | Normative semantics, processing model, fallback behaviour | Reference to clauses |
| | Conformance requirements | |
| Implementation | Example content and expected behaviour | Hosted outside glTF-Community |
| | Test assets | Location |
| | Reference software | 23090-24 library, status |
| | Validator status | Tracking issue, positive/negative cases |
| | Known limitations | |
| Traceability | Source branch / tag / commit | MPEG repository |
| | MPEG public repository link | |
| | Legacy KhronosGroup/glTF pull request | Number and disposition |
| | glTF-Community pull request | Number and state |
| Legal | ISO/IEC copyright notice | Present / absent |
| | Licence status | See [licensing.md](licensing.md) |
| | CLA dependency | Not required / pending / accepted (account) |
| | Contributor and provenance information | |
| | Khronos requirement needing liaison-level resolution | e.g. naming exception |
