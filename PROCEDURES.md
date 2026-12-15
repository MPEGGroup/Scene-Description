<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Procedures for MPEG-I Scene Description glTF extensions

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

This repository is proposed as the living operational source of truth for the
procedures, registration and status tracking of MPEG glTF 2.0 extensions
specified in ISO/IEC 23090-14 (MPEG-I Scene Description) and of the related
conformance work in ISO/IEC 23090-24.

## Relationship to MPEG output documents

| Document | Role |
| --- | --- |
| WG 3 N1835 / MDS 26504 (July 2026) | Approved procedures. Content carried into these pages; see [traceability](docs/traceability.md). |
| m78838 (MPEG#156) | Contribution proposing updates to MDS 26504 for KhronosGroup/glTF-Community. Mapped in [traceability](docs/traceability.md). |
| WG 3 N1891 / MDS 26781 (MPEG#156 recommendations, Hangzhou, 2026-10-23, status Approved) | Adopted Part 14 statement on submission to KhronosGroup/glTF-Community; see [Khronos submission](docs/khronos-submission.md). |
| WG 3 N1896 / MDS 26787 | "Procedures for standard development for ISO/IEC 23090-14", the MPEG#156 successor of MDS 26504. **Not yet reconciled** with these pages. |
| WG 3 N1910 / MDS 26801 | "Draft registration of Khronos extensions 2nd edition and Amd.1". Source for extension status. |
| WG 3 N1897 / MDS 26788 | "Procedures for test scenarios and reference software development for MPEG-I Scene Description" (ISO/IEC 23090-24). |

Rules of precedence:

1. ISO/IEC directives and WG 3 decisions recorded in MPEG output documents
   take precedence over this repository.
2. Until WG 3 approves this repository as the successor, the MPEG output
   documents above remain authoritative. Where this repository and N1896
   differ, N1896 prevails and this repository shall be corrected.
3. Normative identifiers (extension names, clause numbers, document numbers)
   shall be reproduced exactly as in the ISO/IEC text. They shall not be
   changed by an edit in this repository.
4. Existing MPEG repositories (MPEG GitLab, MPEGGroup GitHub, gitlab.com
   projects) are preserved; this repository does not replace them.

## Contents

| Page | Subject |
| --- | --- |
| [docs/projects.md](docs/projects.md) | ISO/IEC 23090-14 and 23090-24 projects, editions and extension lists |
| [docs/extension-development.md](docs/extension-development.md) | Extension principles, naming, workflow stages, delivery obligations, consistency checks, metadata template |
| [docs/khronos-submission.md](docs/khronos-submission.md) | Prefix registration, glTF-Community submission, CLA dependency, legacy pull requests |
| [docs/licensing.md](docs/licensing.md) | ISO/IEC copyright notice, licence information, CLA scope |
| [docs/publication.md](docs/publication.md) | Publication eligibility; public register and restricted record |
| [docs/maintenance.md](docs/maintenance.md) | Maintenance of published extensions; Khronos migration tracking; responsibilities |
| [docs/submission-approval-gate.md](docs/submission-approval-gate.md) | Approval gate for external submissions and publication |
| [docs/conformance.md](docs/conformance.md) | ISO/IEC 23090-24, reference software, test scenarios, validator, test assets |
| [docs/governance.md](docs/governance.md) | Roles, repository responsibilities, continuity |
| [docs/account-transition.md](docs/account-transition.md) | Transition from the technical-preparation account to the official WG 3 GitHub identity |
| [docs/liaison-history.md](docs/liaison-history.md) | Historical index of liaison documents with Khronos |
| [docs/lifecycle.md](docs/lifecycle.md) | Lifecycle stages, transition guards, checklists, approvals, delivery obligations, high-level workflow (N1835 Figure 1) |
| [docs/operations.md](docs/operations.md) | Operating the platform: roles, meeting cycle, register changes, labels, project board, issue forms, public and internal views |
| [docs/automation.md](docs/automation.md) | Workflows, permissions, human gates, proposed repository settings, security, testing |
| [docs/traceability.md](docs/traceability.md) | Requirement-level traceability of N1835, m78838 and N1891 (generated from `registry/requirements.yaml`) |
| [docs/issues-found.md](docs/issues-found.md) | Outdated, duplicated and inconsistent passages found in N1835 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to raise issues and pull requests in this repository |
| [templates/](templates/) | Extension package README skeleton and meeting-report template |
| [registry/extensions.yaml](registry/extensions.yaml) | Machine-readable extension register with lifecycle state (schema in `registry/schema/`); generated views in [docs/status/](docs/status/), the README dashboard and [site/](site/) |
| [registry/lifecycle.yaml](registry/lifecycle.yaml), [registry/milestones.yaml](registry/milestones.yaml), [registry/requirements.yaml](registry/requirements.yaml) | Lifecycle model, milestone calendar, procedure requirements |
| [tools/](tools/) | Package validator, provenance manifest, transform replay, registry report generator, publication and format checks |
| [migration/edition1/](migration/edition1/) | Provenance manifest and documented changes of the Edition 1 migration |

## Conventions

- "shall" denotes a requirement of this procedure, "should" a recommendation,
  "may" a permission.
- Statuses not verifiable from the cited sources are written as
  "to be confirmed from <identifier>".
- Each page carries a PROPOSED status line until WG 3 approval.
