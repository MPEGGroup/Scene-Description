<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Extension lifecycle

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). Machine-readable model:
[registry/lifecycle.yaml](../registry/lifecycle.yaml). Checked by
`tools/lifecycle.py`. The stage descriptions and obligations themselves are in
[extension-development.md](extension-development.md#3-workflow-stages); this
page explains how the register records progress and what controls a change of
stage.

The lifecycle model is an operational aid. A stage records what WG 3, ISO or
Khronos has already done; it never replaces a WG 3 decision. Every approval in
the register is a record of a human decision taken elsewhere (WG 3 output
document, meeting decision, ISO/IEC publication, or the approval record of the
[submission and publication gate](submission-approval-gate.md)). No workflow or
tool adds an approval or changes a stage.

## Stages

| Stage | Meaning | Enters when (in addition to all earlier requirements) |
| --- | --- | --- |
| `proposed` | A technology proposal exists | Proposal issue or input contribution recorded |
| `tuc` | Technologies under Consideration | Use case, overlap analysis, coordinator; WG 3 accepts it into the TuC |
| `development` | In a WD or amendment text | Required content (schema, semantics, processing model, conformance); naming rules; schema and draft synchronised; WG 3 decision; incorporation meeting recorded |
| `mpeg-approved` | Text approved at an ISO stage and snapshot tagged | One-meeting deliverables; immutable tag; consistency checks; WG 3 approval at DIS/FDIS or ISO publication |
| `published` | Package in the MPEG public repository | Publication basis; public package; licence metadata; publication gate approval |
| `khronos-submitted` | Pull request open in KhronosGroup/glTF-Community | Prefix registered; CLA accepted; package validated; legacy disposition; pull request and submission data recorded; review tracking; submission gate approval |
| `khronos-hosted` | Merged in glTF-Community | Hosted location recorded; superseded material marked |
| `maintained` | Deliverables complete; under maintenance | Two-meeting deliverables; validator rules; implementation, conformance and validator states; WG 3 confirmation |
| `superseded`, `withdrawn` | Terminal | WG 3 decision (and successor for `superseded`) |

Submission to Khronos and adoption by Khronos are separate milestones
(`khronos-submitted`, `khronos-hosted`): an extension can be complete for the
ISO/IEC project while it still awaits Khronos review. Each register entry also
records separate status dimensions shown on the dashboard: `mpeg_approval`,
`publication`, `khronos`, `implementation`, `conformance` and `validator`.
`null` means that no source evidences a value; it is never replaced by a guess.

## Transition guards

- **Forward:** one stage at a time. A stage cannot be skipped. The target
  stage's checklist items, approvals, dimension values and fields must all be
  recorded, together with those of every earlier stage.
- **Blocked:** while `lifecycle.blocked` is set, no forward transition is
  possible.
- **Backward:** allowed only with a recorded WG 3 decision for that transition
  (`for_transition` in the approval), e.g. returning a feature to the TuC after
  a missing deliverable. The decision must be added in the same pull request;
  an approval bound to one transition never counts for another stage.
- **Approval records:** an approval counts only if its `record` cites a
  document (WG 3 N-number, m-number, MDS number, ISO/IEC reference or https
  URL). Placeholders and duplicate approvals for the same gate are reported.
- **New entries:** an entry added to the register (or renumbered) is checked as
  a whole against the model; entering beyond `proposed` is a consequential
  change.
- **Terminal:** `superseded` or `withdrawn` need a WG 3 decision.
- **Grandfathering:** extensions approved before these procedures carry a
  `grandfathered` record naming the stage up to which earlier requirements are
  deemed met and why (normally: ISO/IEC publication is the approval record).
  It covers only requirements of the entry's current stage or earlier, and
  never requirements of later stages (`tools/lifecycle.py check` reports a
  record that tries). A new or changed grandfathering record must cite the WG 3
  decision that authorises it (`grandfathered.decision`); the PR quality gate
  fails without it and lists every grandfathering change as consequential.

Check a planned change before opening the pull request:

```
python -I tools/lifecycle.py transition 14 khronos-submitted
```

The pull-request gate re-evaluates every stage change in
`registry/extensions.yaml` with the same rules ([automation](automation.md#human-gates)).

## Checklists

Checklist items are defined once in `registry/lifecycle.yaml` (`checklist`) with
the requirement they implement. An entry records each item as
`{done: true|false, evidence: <reference>}`. An item marked done without
evidence is an error. Evidence is a public reference only: a commit, a pull
request, a tool report, an ISO/IEC publication, a WG 3 document number.

## Approvals

| Gate | Decided by | Record |
| --- | --- | --- |
| `wg3-tuc` | WG 3 | contribution disposition or output document |
| `wg3-wd` | WG 3 | output document |
| `wg3-stage` | WG 3 / ISO | output document or ISO/IEC publication |
| `publication-gate` | gate approver | approval record ([gate](submission-approval-gate.md)) |
| `submission-gate` | gate approver | approval record |
| `wg3-maintenance` | WG 3 | output document or meeting decision |
| `wg3-supersede` | WG 3 | output document |

Approval records in the register name the record, never the content of a
restricted document. A pull request that adds an approval record needs the
`human-approval:confirmed` label from a maintainer who checked the record,
confirmed by a review on the head commit
([automation](automation.md#human-gates)).

## Blocked

| `reason_class` | Use |
| --- | --- |
| `normative-discrepancy` | The published ISO/IEC text, a schema and a repository disagree. Needs a WG 3 decision or a maintenance action. Use the *Normative discrepancy* issue form. |
| `external-dependency` | Repository, CLA, licensing or infrastructure issue. It is recorded as an external dependency and raised through the MPEG–Khronos liaison process; it is not a technical gap of the extension. |
| `decision-pending` | A recorded decision (WG 3, coordinator, Khronos review) is open. |
| `missing-deliverable` | A delivery obligation is overdue (see below). |

## Delivery obligations

Counted in MPEG meetings from `lifecycle.incorporated_meeting`, the meeting at
which the technology first entered the WD or amendment text
([extension-development](extension-development.md#5-delivery-obligations)):

- within one meeting: valid example, expected behaviour, dependency
  information, validator tracking issue (`one_meeting_deliverables`);
- within two meetings: reference implementation or agreed path, positive and
  negative validation cases, test-scenario evidence, implementation-status
  update (`two_meeting_deliverables`).

`tools/deadlines.py` reports due and overdue obligations, the meeting milestones
of [registry/milestones.yaml](../registry/milestones.yaml) and dated external
milestones such as the Khronos vendor migration deadline. If a deliverable is
missing, the editor adds a note to the draft, the register shows the missing
item (`blocked: missing-deliverable`), and WG 3 decides to retain the feature,
return it to the TuC, defer it or remove it. Nothing is removed automatically.

## High-level workflow

Figure 1 of WG 3 N1835 shows the relation between ISO stages, repositories and
Khronos. The diagram below carries its content. Internal project names are
generalised to "MPEG internal repository"; the Khronos target is updated to
KhronosGroup/glTF-Community (WG 3 N1891), and publication and submission pass
the approval gate. The last two points are proposed changes.

```mermaid
flowchart LR
  subgraph ISO["ISO/IEC stages"]
    WD --> CD --> DIS --> FDIS --> IS
  end
  subgraph INT["MPEG internal repository"]
    B["development branch per feature"]
  end
  subgraph PUB["MPEG public repositories (GitHub)"]
    P["MPEGGroup/Scene-Description (packages, register)"]
    G["MPEGGroup/glTF (submission branches)"]
  end
  K["KhronosGroup/glTF-Community"]
  WD -- "create branch" --> B
  CD -- "tag: edition + ISO stage" --> B
  DIS -- "tag: edition + ISO stage" --> B
  FDIS -- "tag: edition + ISO stage" --> B
  B -- "publication gate" --> P
  B -- "copy to submission branch" --> G
  G -- "submission gate: pull request" --> K
  K -- "review comments" --> P
  P -. "public comments: input for national bodies and editors" .-> DIS
```

- **Branches and tags.** A development branch is created when the technology
  enters the WD. At CD, DIS and FDIS the branch is tagged with edition and ISO
  stage (`iso_snapshot_tag`). Changes after a ballot go on a new branch and
  never alter a tagged snapshot.
- **Two internal and two public repositories.** The internal repositories
  (extension packages, glTF fork) correspond to the public MPEGGroup
  repositories ([governance](governance.md#3-repository-responsibilities)).
  Content is copied to the public side; work happens on branches.
- **Public feedback and ballots.** During DIS/FDIS ballots, comments raised in
  the public repository are input for national bodies and editors. They are not
  a ballot channel: formal comments are made by national bodies through the ISO
  process.
- **Khronos.** The legacy route (pull requests to KhronosGroup/glTF from
  MPEGGroup/glTF, with the fork synchronised from upstream) is replaced by
  KhronosGroup/glTF-Community ([Khronos submission](khronos-submission.md#1-basis)).

## Principles

- **Timely visibility.** Approved extensions are made visible to Khronos and the
  public without delay after the publication basis exists. The dashboard shows
  the stage and readiness, and the deadline report flags waiting items.
- **ISO rules first.** The workflow does not contradict ISO rules and policies;
  restricted material stays outside public repositories
  ([publication](publication.md)).
- **One source of truth.** The register is authoritative for status; generated
  views are never edited by hand.
