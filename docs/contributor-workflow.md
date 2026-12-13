<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Contributor workflow

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This is a one-page path from an idea to a registered, implemented and validated extension. It is a short
guide; the detailed procedures are in [extension-development.md](extension-development.md) and
[lifecycle.md](lifecycle.md) for Part 14, and in [part24.md](part24.md) for Part 24. The MPEG output documents
remain authoritative until WG 3 adopts this environment.

```text
 Part 14 (specification)                          Part 24 (software and tests)
 ───────────────────────                          ────────────────────────────
 1 Proposal + overlap analysis ── test scenario ──► scenario agreed (GitLab test-assets)
 2 TuC → WD/CD (schema, semantics,
   processing model, conformance)
 3 Technology added at meeting N ───────────────► example content    by N+1 (GitLab assets)
                                                  reference impl.    by N+2 (GitLab reference)
                                                  validator rules    by N+2 (GitLab validator)
 4 MPEG approval, ISO stage snapshot
 5 Public package in this repository ◄──────────── status shown in the register and extension pages
 6 Khronos glTF-Community submission
 7 Maintenance (defects, discrepancies, amendments)
```

## Steps

| Step | What you do | Where | Evidence that shows up here |
| --- | --- | --- | --- |
| 1 Propose | Issue form **Technology proposal**; an MPEG input contribution with a use case, scope, dependencies and an overlap analysis against Khronos and MPEG extensions; issue form **Test scenario** | This repository (public summary); MPEG document system | Proposal issue; scenario issue |
| 2 Develop | Schema, semantics, processing model and conformance requirements in the TuC, then in the WD/CD. One development branch per feature | MPEG GitLab; MPEG documents | Register entry at stage *development* |
| 3 Deliver for Part 24 | Example content within one meeting; reference implementation and validator rules (positive and negative cases) within two meetings; test assets with a README and Git LFS | MPEG GitLab ([part24.md](part24.md)) | Deliverable status in the extension page (verified, in review, claimed, not found, unknown) |
| 4 Approve | WG 3 approval; immutable tag of the ISO-stage snapshot | MPEG GitLab; MPEG output documents | Register: MPEG approval, ISO stage |
| 5 Publish | Public package (README, schema) once eligible for publication | This repository (pull request; [publication.md](publication.md)) | Extension folder; register stage *published* |
| 6 Register with Khronos | Package from the ISO-tagged source, submitted by the designated representative under WG 3 N1891 | KhronosGroup/glTF-Community ([khronos-submission.md](khronos-submission.md)) | Register: Khronos state, pull request |
| 7 Maintain | Defects, normative discrepancies, implementation feedback; amendments for normative changes | Issue forms; MPEG contributions | Known gaps in the extension page; [known-discrepancies.md](known-discrepancies.md) |

## Implementation experience from outside MPEG

Independent implementations, for example the 5G-MAG Reference Tools, are welcome evidence that an extension can be
implemented. Report them with the **Implementation evidence** form. They are recorded as external implementation
experience and do not replace the Part 24 deliverables. If external code or content is to become MPEG reference
software or a test asset, it goes through an MPEG input contribution and the Part 24 procedures, including
licensing ([ecosystem.md](ecosystem.md)).

## Roles

| Role | Responsibility in this workflow |
| --- | --- |
| Proponent / extension coordinator | Owns the proposal and the package; delivers or tracks the Part 24 deliverables |
| Part 24 editors, GitLab managers | Accept merge requests; manage access to MPEG GitLab |
| Register maintainer | Records status and evidence in `registry/`; keeps the views generated |
| Scene Description BoG chair | Reviews progress at each meeting; coordinates Khronos registration |
| WG 3 | Decides on content and publication; under N1771 3.1 a feature without its deliverables is expected to be removed (the N1896 draft proposes a recorded WG 3 decision) |

Role definitions: [governance.md](governance.md).
