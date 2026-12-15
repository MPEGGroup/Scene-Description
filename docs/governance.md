<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Governance

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). Role holders are designated by
WG 3 and recorded in MPEG output documents; this page names roles only. Role
holders as of MPEG#156 are to be confirmed from N1896 / MDS 26787.

## 1 Authority

WG 3 decides on the content of ISO/IEC 23090-14 and 23090-24, on submission to
Khronos (MPEG#156: WG 3 N1891 / MDS 26781, 2026-10-23, Approved) and on this procedure. GitHub repository settings
and permissions implement those decisions; they confer no decision authority.

## 2 Roles

| Role | Responsibilities | Designated by |
| --- | --- | --- |
| Scene Description BoG chair | Runs the BoG; maintains this procedure as its editor unless another editor is designated; approves meeting reports; requests liaison actions | WG 3 |
| AHG chairs | Run intersessional work under the AHG mandates | WG 3 |
| Extension coordinator (per extension or feature) | Owns the package; consistency checks; responds to Khronos review via MPEG issues; tracks delivery obligations | WG 3 / BoG |
| Register maintainer | Keeps `registry/` consistent with MPEG output documents and pull-request states; prepares status for each meeting | BoG chair |
| Authorized CLA signatory | Accepts the Khronos Community Hosting CLA through `mpeg-systems`, after confirming the Submitter entity | WG 3 leadership under N1891 |
| Repository submitter | Operates `mpeg-systems`; opens and maintains glTF-Community pull requests; posts approved comments on legacy pull requests | WG 3 leadership |
| GitLab managers | Manage access to the MPEG GitLab projects (WG 3 N1771; [repositories.md](repositories.md)) | BoG |
| GitHub managers | Manage MPEGGroup repositories (permissions, branch protection, templates) and the `mpeg-systems` account security | WG 3 leadership |
| Editors of output documents | Keep TuC, WD/CD/DIS and registration documents consistent with the register | WG 3 |

The authorized CLA signatory and the repository submitter may be the same
person. The `mpeg-systems` account credentials (second factors, recovery codes)
shall be held by at least two officers (see
[account-transition.md](account-transition.md#3-account-security)).

## 3 Repository responsibilities

| Location | Purpose | Authoritative for |
| --- | --- | --- |
| MPEG GitLab (members only) | Contributions, MPEG issues; two internal repositories (extension packages and a glTF fork) with development branches and ISO snapshot tags | Draft text and internal history |
| MPEG GitLab `MPEG/Systems/SceneDescription` (members only; WG 3 N1771) | Reference software, conformance software, carriage library, test scenarios and assets; the gitlab.com group named in N1835 is superseded | 23090-24 software and test material ([repositories.md](repositories.md)) |
| GitHub `MPEGGroup/glTF` | Public draft extension packages; submission branches (public counterpart of the internal glTF fork) | Public drafts |
| GitHub `MPEGGroup/extensions` | Public counterpart of the internal extension-package repository (N1835 Figure 1); content now carried by this repository | Historical |
| GitHub `MPEGGroup/Scene-Description` (this repository) | Procedures, register, public comments | Operational procedure and status (once approved) |
| GitHub `KhronosGroup/glTF-Community` | Khronos-hosted MPEG vendor extensions | Hosted copy only; ISO/IEC text remains normative |
| GitHub `KhronosGroup/glTF` | Historical vendor extensions and legacy pull requests | Historical only |

Public comments are welcome in this repository. Personal data shall not be
posted; members-only content shall not be copied into public repositories.

## 4 Continuity on leadership change

1. Role changes shall be recorded at the MPEG meeting at which they take
   effect and reflected in this page's source (N1896 successor).
2. Repository permissions shall be granted to roles, not retained by former
   holders: on change, the outgoing holder transfers access and the GitHub
   managers remove superseded permissions.
3. The `mpeg-systems` identity persists across leadership changes. Its credentials
   shall be rotated and the recovery material re-issued to the incoming
   officers (see [account-transition.md](account-transition.md#9-continuity)).
4. A signed CLA is tied to the GitHub account; a change of officer does not
   require re-signing, but the register shall record who accepted it and on
   whose behalf.
5. No operational information shall depend solely on a personal repository,
   personal mailbox or personal spreadsheet.
