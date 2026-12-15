<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Issues and feedback

Back to the [entry point](../README.md).

> **Open now: please use the issue system.** Questions, feedback, defect reports, implementation
> evidence, test scenarios and validator reports are welcome today as GitHub issues in
> [MPEGGroup/Scene-Description](https://github.com/MPEGGroup/Scene-Description/issues).
> Anyone with a GitHub account can open one; you do not need to be an MPEG member or have any
> permission in the repository.

**What is operational and what is proposed.** Reporting, discussing and tracking issues is
operational: issues are read, classified and discussed by the MPEG-I Scene Description ad hoc
group. The *formal development procedures* that some forms refer to (the extension lifecycle,
the publication and submission gates, approval records) are proposals to WG 3 and are not yet
adopted; until WG 3 adopts them, the MPEG output documents remain authoritative
([PROCEDURES.md](../PROCEDURES.md)). An issue never replaces an MPEG input contribution or a
WG 3 decision, but it is the right place to raise, prepare and follow one.

**This repository is public.** Post only information that is eligible for publication
([publication rules](publication.md)): no identifiers, clause pointers or text of unpublished
working drafts or amendments, no members-only documents, no personal e-mail addresses and no
private correspondence. Cite MPEG documents by number. Normative changes are made through MPEG
input contributions at [MPEG meetings](https://www.mpeg.org/meetings/); an issue can prepare them.

## Start here

| I want to | Go to |
| --- | --- |
| Ask a question or give feedback | [Question or feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml) |
| Report something wrong in a schema, example, README, tool or page | [Technical defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml) |
| Raise an issue about one extension | The extension's page in the [catalogue](extensions/README.md): its section "Issues and feedback" opens the right form with the extension filled in |
| See what is already open | [Open issues](https://github.com/MPEGGroup/Scene-Description/issues?q=is%3Aissue%20is%3Aopen) |
| Follow the migration of an extension to Khronos | [Extension owners](contributors.md) (one issue per extension group) |
| Report how glTF-Validator handles an MPEG extension | [Validator issue or contribution](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml) |
| See the work across extensions, migration, validator, conformance and meetings | [MPEG Scene Description operations project](https://github.com/orgs/MPEGGroup/projects/2) |

## Which form

Choose the form that matches what you want to say. Each form sets its labels itself, and the
completeness check comments if required information is missing (label `needs-info`).

| Form | Use it when |
| --- | --- |
| [Question or feedback](https://github.com/MPEGGroup/Scene-Description/issues/new?template=15-feedback.yml) | You have a question, a suggestion or feedback on an extension, the documentation or this website |
| [Technical defect](https://github.com/MPEGGroup/Scene-Description/issues/new?template=03-technical-defect.yml) | A schema, example, README, tool or generated page of this repository is wrong |
| [Normative discrepancy](https://github.com/MPEGGroup/Scene-Description/issues/new?template=04-normative-discrepancy.yml) | The ISO/IEC text, a schema and this repository (or a Khronos copy) disagree |
| [Validator issue or contribution](https://github.com/MPEGGroup/Scene-Description/issues/new?template=14-validator.yml) | glTF-Validator reports a false error, misses a check or crashes on an MPEG extension, or you offer test files |
| [Implementation evidence](https://github.com/MPEGGroup/Scene-Description/issues/new?template=12-implementation-evidence.yml) | An implementation, validator, content or demonstration exists and should be recorded |
| [Test scenario](https://github.com/MPEGGroup/Scene-Description/issues/new?template=11-test-scenario.yml) | You propose content an implementation should process (WG 3 N1771 clause 2.3) |
| [Conformance](https://github.com/MPEGGroup/Scene-Description/issues/new?template=08-conformance.yml) | You contribute conformance material or test assets |
| [Implementation](https://github.com/MPEGGroup/Scene-Description/issues/new?template=07-implementation.yml) | You track reference software and validator status of an extension |
| [Technology proposal](https://github.com/MPEGGroup/Scene-Description/issues/new?template=01-technology-proposal.yml) | You propose a new technology or extension (before the Technologies under Consideration) |
| [Extension development](https://github.com/MPEGGroup/Scene-Description/issues/new?template=02-extension-development.yml) | You track one extension through its lifecycle stages (extension coordinators) |
| [Maintenance](https://github.com/MPEGGroup/Scene-Description/issues/new?template=10-maintenance.yml) | A published extension needs a corrigendum, amendment, editorial fix or Khronos synchronisation |
| [Extension migration](https://github.com/MPEGGroup/Scene-Description/issues/new?template=13-extension-migration.yml) | A legacy KhronosGroup/glTF extension pull request moves to KhronosGroup/glTF-Community (one feature group per issue) |
| [Khronos submission](https://github.com/MPEGGroup/Scene-Description/issues/new?template=06-khronos-submission.yml) | You track a prefix registration, submission or Khronos review |
| [Publication](https://github.com/MPEGGroup/Scene-Description/issues/new?template=05-publication.yml) | An extension package or register information is prepared for publication (publication gate) |
| [Procedure change](https://github.com/MPEGGroup/Scene-Description/issues/new?template=09-procedure-change.yml) | You propose a change to the procedures, the lifecycle model, the register schema or the automation |

## What happens next

1. **Completeness.** A workflow checks the issue against its form and adds `needs-info` if
   required information is missing. It never changes your text.
2. **Classification.** A maintainer checks the issue and adds the controlled labels: the
   extension (`ext:<identifier>`, only identifiers in the public register), the lifecycle stage
   and, where relevant, the meeting milestone (for example `MPEG#157`). The form already set
   `form:` and `type:`.
3. **Project.** Classified issues are added to the [MPEGGroup project](https://github.com/orgs/MPEGGroup/projects/2) with views per extension,
   migration, validator, conformance and meeting cycle
   ([operations](operations.md#issue-classification-and-the-project)).
4. **Discussion and decision.** Issues are discussed in the issue and, where a decision is
   needed, at the MPEG-I Scene Description ad hoc group or the MPEG meeting named in the
   milestone. Decisions are recorded on the issue with the MPEG document number.

There is no guaranteed response time; the milestone shows the meeting cycle in which an issue
is planned.

## Elsewhere

- Khronos rules for vendor extensions:
  [KhronosGroup/glTF-Community vendor rules](https://github.com/KhronosGroup/glTF-Community/blob/main/vendors/README.md).
  Packages are submitted to Khronos only by the MPEG submission account after the submission gate;
  please raise MPEG extension questions here first.
- Validator development: [MPEGGroup/glTF-Validator](https://github.com/MPEGGroup/glTF-Validator).
  Use the validator form here to report how it handles MPEG extensions.
- Procedures and contribution workflow: [PROCEDURES.md](../PROCEDURES.md),
  [contributor workflow](contributor-workflow.md).
