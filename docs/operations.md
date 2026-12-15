<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Operating the platform

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). For register maintainers, chairs,
editors and extension coordinators. Contributors start at the
[README](../README.md#start-here).

## Principles

1. **The ISO/IEC text and WG 3 decisions prevail.** This repository records and
   checks; it does not decide. Approvals are records of human decisions.
2. **One source of truth per kind of information** (register, lifecycle model,
   milestones, requirements); every view is generated
   ([README](../README.md#sources-of-truth)).
3. **Public by default, restricted by rule.** Only information eligible for
   publication is stored here; restricted information stays in controlled WG 3
   storage ([publication](publication.md)).
4. **Timely visibility.** Approved extensions are made visible to Khronos and the
   public as soon as a publication basis exists; the dashboard and the weekly
   report show what is waiting and for whom.
5. **Automation reports, humans act.** Workflows validate, report and label for
   completeness; they never publish, submit, approve, merge or change a stage
   ([automation](automation.md)).

## Roles

The roles are defined in [governance](governance.md#2-roles) and in
`registry/lifecycle.yaml` (`roles`). Names of role holders are published only
when WG 3 publishes them.

| Role | Operational duties here |
| --- | --- |
| Register maintainer | Reviews register pull requests; runs the checks with the restricted record before publication-relevant merges; regenerates views; keeps labels and the project board aligned |
| BoG chair | Sets `human-approval:confirmed` on procedure changes after WG 3 decisions; prepares the meeting report |
| Gate approver | Approves publication and external submission ([gate](submission-approval-gate.md)); records approvals |
| Extension coordinator | Keeps the entry's checklist evidence current; answers Khronos review comments through the tracking issue |
| Editor | Records ISO stages, snapshot tags and missing-deliverable notes |
| Liaison officer | Raises external dependencies through the MPEG–Khronos liaison process |

## Meeting cycle

Before each MPEG meeting:

1. Run `python -I tools/weekly_report.py` and `python -I tools/deadlines.py --meeting <n>`;
   check due and overdue delivery obligations and the Khronos status.
2. Review the project and time-plan information (`docs/projects.md`), taking the
   status from the ISO project pages and the WG 3 output documents; historical
   statuses are not carried forward.
3. Prepare the meeting report from [templates/meeting-report.md](../templates/meeting-report.md),
   including prefix, CLA, pull-request and blocker status and validator progress.

At the meeting: WG 3 decisions on stages, missing deliverables, exceptions and
publication are taken in the usual way and recorded in output documents.

After the meeting: record the decisions in the register through pull requests
(approval records cite the output documents), update `registry/milestones.yaml`
with confirmed meeting dates, and close or relabel issues.

Public comments raised in this repository during a ballot are input for
national bodies and editors; formal ballot comments are made by national bodies
through the ISO process ([lifecycle](lifecycle.md#high-level-workflow)).

## Repositories

| Repository | Visibility | Use |
| --- | --- | --- |
| MPEGGroup/Scene-Description | public | procedures, register, dashboard, extension packages, issues |
| MPEGGroup/glTF | public | submission branches for Khronos pull requests |
| MPEG internal repositories (extension packages, glTF fork) | MPEG members | development branches and stage tags |
| WG 3 document system | MPEG members | output documents, input contributions, restricted record |
| KhronosGroup/glTF-Community | public | hosted vendor extensions |

Details: [governance](governance.md#3-repository-responsibilities).

## Register changes

1. Edit `registry/extensions.yaml` in a branch. For a stage change, record the
   checklist evidence and approval records first, then check:
   `python -I tools/lifecycle.py transition <id> <stage>`.
2. Run the checks: `python -I tools/registry_report.py --check`,
   `python -I tools/lifecycle.py check`, `python -I tools/deps_check.py`,
   `python -I tools/publication_check.py`.
3. Regenerate the views: `python -I tools/registry_report.py`,
   `python -I tools/dashboard.py`, `python -I tools/traceability.py`.
4. Open a pull request with the register or procedures template. The quality gate
   lists the human approvals needed; a maintainer sets
   `human-approval:confirmed` after checking them and confirms it with a
   review on the head commit containing that line (a push after the review
   needs a new review).
5. Before merging anything that changes publication-relevant content, the
   register maintainer runs
   `python -I tools/publication_check.py --restricted <record> --commits <base>..HEAD`
   locally with the restricted record (never in CI).

## Labels, milestones and the project board

The label set is in [.github/labels.yml](../.github/labels.yml); per-extension
labels `ext:<identifier>` are derived from the register. Milestones come from
[registry/milestones.yaml](../registry/milestones.yaml). The project board
(fields and views) is described in [.github/project.yml](../.github/project.yml).

Initial setup, by a repository administrator as part of the deployment ([automation](automation.md#deployment)):

```
python -I tools/bootstrap_github.py --repo MPEGGroup/Scene-Description          # read-only plan against the live state
python -I tools/bootstrap_github.py --repo MPEGGroup/Scene-Description --restricted <record> \
    --apply --confirm MPEGGroup/Scene-Description                               # labels and milestones
python -I tools/bootstrap_github.py ... --apply --confirm ... --issues          # seed issues (public!)
python -I tools/bootstrap_github.py --project                                   # prints the project commands
```

The tool is idempotent: re-running it creates only what is missing and never
deletes or closes anything. Seed issues carry a marker and are created once.

## Issue classification and the project

Contributors start from [Issues and feedback](feedback.md) or from the
"Issues and feedback" section of an extension page, which opens the right form
with the extension filled in. Classification is controlled:

| What | Set by | Controlled by |
| --- | --- | --- |
| `form:` and `type:` labels | the issue form | the form definition |
| `needs-info` | issue completeness workflow | the form's required fields |
| `ext:<identifier>` labels | `tools/project_sync.py --apply`, run by a maintainer | only identifiers in the public register; unknown identifiers are reported, never labelled |
| stage, blocked, gate, role and approval labels; milestone (meeting cycle) | a maintainer at triage | the label set and `registry/milestones.yaml` |
| project fields Area, Extension, Stage, Readiness | `tools/project_sync.py --apply` | form label, register and `tools/lifecycle.py` |

The organization project [MPEG Scene Description operations](https://github.com/orgs/MPEGGroup/projects/2)
(public, number 2; fields and views in
[.github/project.yml](../.github/project.yml)) has views per extension, for
migration, validator, conformance and implementations, and for the meeting
cycle. It is a coordination and planning tool: it never records an approval
or a WG 3 decision. Views were created with the GraphQL mutations
`createProjectV2View` and `updateProjectV2View` (layout, filter, visible
fields); grouping is set once by hand in the web interface.

```
python -I tools/project_sync.py --repo MPEGGroup/Scene-Description --project 2               # plan (read only)
python -I tools/project_sync.py --repo MPEGGroup/Scene-Description --project 2 \
    --apply --confirm MPEGGroup/Scene-Description                                       # labels, items, fields
```

The tool needs the `project` scope of the maintainer's own `gh` login. It adds
labels and project items and sets fields; it never removes a label, edits issue
text, changes the state of an issue or writes anything that is not an
identifier or a register value. No workflow runs it: a workflow would need a
token with organization project write access (a decision for the MPEGGroup
owners).

## Issue forms

| Form | Use |
| --- | --- |
| Technology proposal | new technology before the TuC |
| Extension development | lifecycle tracking of one extension |
| Technical defect | defects in schemas, examples, tools, pages |
| Normative discrepancy | published text, schema and repository disagree |
| Publication | publication gate preparation |
| Khronos submission | prefix, migration, submissions, Khronos review |
| Implementation | reference software and validator |
| Conformance | conformance material, scenarios, assets |
| Procedure change | changes to procedures, model, schema, automation |
| Maintenance | changes to published extensions |
| Extension migration | one extension group: baseline, prepared package, findings, checklist, validation, review request ([extension owners](contributors.md)) |

The forms replace the earlier nine forms of the contributor environment draft (new extension,
extension update, Khronos migration, Khronos registration, validator,
conformance and test assets, normative maintenance, licensing and provenance,
external review); their fields are carried into the forms above.

## Public and internal views

| View | Where | Content |
| --- | --- | --- |
| Public dashboard | README and `site/` | public register only |
| Public status pages | `docs/status/` | public register only |
| Internal status views | generated locally with `--restricted`, outside every repository | public register + restricted record |
| Internal issues and evidence | WG 3 document system | restricted material |

The rules are in [publication](publication.md#6-operational-channels).

## Retiring duplicate spreadsheets

Operational spreadsheets that duplicate the register are retired after WG 3
adoption: the register maintainer compares them field by field with the register,
records differences as register changes or decisions, freezes the spreadsheet
(read-only, with a pointer to this repository), runs both in parallel for one
meeting cycle, and archives the frozen copy in the WG 3 document system.
