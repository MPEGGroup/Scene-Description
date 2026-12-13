<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Submission to KhronosGroup/glTF-Community

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md). Implements stage 5 of
[extension-development.md](extension-development.md#stage-5--khronos-submission).
To be reconciled with WG 3 N1896 / MDS 26787.

## 1 Basis

- Khronos hosts vendor extensions in
  [KhronosGroup/glTF-Community](https://github.com/KhronosGroup/glTF-Community),
  outside the Khronos IP Framework. The rules are in that repository's
  [vendors/README.md](https://github.com/KhronosGroup/glTF-Community/blob/main/vendors/README.md),
  [CONTRIBUTING.md](https://github.com/KhronosGroup/glTF-Community/blob/main/CONTRIBUTING.md)
  and [CLA.md](https://github.com/KhronosGroup/glTF-Community/blob/main/CLA.md).
  Where this page and those files differ, the Khronos files prevail for
  repository mechanics.
- WG 3 decision at MPEG#156 (WG 3 N1891, Part 14):

  > The WG 03 approves submission of the MPEG Scene description glTF extension
  > packages to KhronosGroup/glTF-Community under the Khronos Community Hosting
  > CLA while retaining the applicable ISO/IEC copyright notice and licensing
  > information. The WG 03 recommends the leadership of WG 03 take reasonable
  > actions for submission.

  The adopted text does not name an individual signatory. (m78838 had proposed
  naming the Scene Description BoG chair; that wording was not adopted.) The
  authorized CLA signatory is therefore designated by WG 3 leadership under
  this recommendation and recorded per [governance.md](governance.md#2-roles).
- Khronos transition deadline for vendor extensions in KhronosGroup/glTF:
  the 31 December 2026 date of glTF-Community `vendors/README.md` is no longer
  enforced, and no replacement deadline has been set (Khronos coordination,
  December 2026). Unmigrated vendor extensions will still be archived later.
  The current state, including the guidance that applies to all MPEG
  extensions, is in [registry/khronos.yaml](../registry/khronos.yaml) and
  [khronos-status.md](khronos-status.md).

## 2 Identities

- Submissions shall be made from the official WG 3 GitHub identity
  `mpeg-systems` (see [account-transition.md](account-transition.md)).
- The temporary technical-preparation identity `haudiobe` shall not accept
  the Community Hosting CLA and shall not open pull requests in
  KhronosGroup/glTF-Community.
- The CLA shall be accepted through `mpeg-systems` by the authorized
  representative.

## 3 Order of submissions

1. Prefix registration pull request.
2. Edition 1 migration pull request.
3. New-extension pull requests (second edition, Amd 1, later), batched.
4. Single-extension update pull requests.

## 4 Prefix registration

1. `MPEG` is listed in glTF-Community `vendors/LEGACY_PREFIXES.md` as a
   reserved legacy prefix (original request KhronosGroup/glTF #1754). It can
   only be registered by the organization that controls it.
2. The pull request shall contain only `vendors/MPEG.txt` with the fields
   `SPDX-FileCopyrightText`, `Prefix: MPEG`, `Owner`, `Contact`. The values
   shall be decided by WG 3 leadership; a role-based URL or mailbox shall be
   used for `Contact`, not a personal address.
3. The pull request description shall link KhronosGroup/glTF #1754 and, if the
   owner name differs from the legacy list, explain the relationship.
4. This is the first pull request of `mpeg-systems` and triggers the CLA request
   (clause 6).

## 5 Edition 1 migration

1. The nine first-edition extensions in KhronosGroup/glTF
   `extensions/2.0/Vendor/` (listed in [projects.md](projects.md#31-isoiec-23090-14-first-edition))
   shall be migrated in **one** pull request.
2. Each folder is copied to `extensions/MPEG/MPEG_<name>/`. Git history may be
   preserved; it is not required.
3. Sample models and assets (`.gltf`, `.glb`, `.bin`, textures) shall be left
   out and hosted by MPEG; the specification links to them and to a viewer.
   Khronos confirmed (December 2026) that vendors may host example assets and
   viewers externally. Figures and screenshots illustrating the specification
   may go in `figures/`.
4. Every file shall carry copyright and licence information (in-file SPDX
   header, or a `REUSE.toml` annotation for JSON schemas and images); the
   values follow [licensing.md](licensing.md). The annotations go in one
   `REUSE.toml` **per extension directory**, with paths relative to that
   directory (`path = "**"`); the repository-level `REUSE.toml` of
   glTF-Community is not changed. This follows the review of
   [glTF-Community pull request 14](https://github.com/KhronosGroup/glTF-Community/pull/14#issuecomment-7651481693)
   and is still under discussion there. `tools/reuse_local.py --write`
   generates the files from each README's SPDX header and `--check` verifies
   them; `tools/mpeg_ext_validate.py --run-reuse` runs the same check
   (`reuse-layout`, `root-reuse-unchanged`). Removing a directory's
   `REUSE.toml` would silently fall back to the repository default
   (Khronos, CC-BY-4.0), which `reuse lint` does not report, so the
   layout check is required.
5. IP Status and Trademarks sections shall be added; links pointing into
   KhronosGroup/glTF shall be fixed.
6. A row per extension shall be added to glTF-Community `extensions/README.md`.
7. `pre-commit run --all-files` and `reuse lint` shall pass.
8. After merge, KhronosGroup/glTF shall be notified (issue or pull request) so
   the old folders are replaced with a link to the new location. The old
   folders shall not be deleted by MPEG.

## 6 CLA — external dependency

- The Khronos Community Hosting CLA is requested automatically on the first
  pull request of a GitHub account and must be completed before that pull
  request can be merged. Later pull requests from the same account do not
  require re-signing.
- CLA acceptance is a **publication dependency**, separate from technical
  readiness. A package is technically ready when it passes the checks of
  [extension-development.md](extension-development.md#7-required-consistency-checks);
  a missing CLA shall not be reported as technical incompleteness.
- Before acceptance, the authorized representative shall confirm on whose
  behalf the CLA is accepted (CLA §1.2 "Submitter", §3.1 "Authority") and that
  this is consistent with the N1891 statement. Legal review shall be obtained
  where WG 3 leadership requires it.
- The scope of the CLA is defined in [licensing.md](licensing.md#4-scope-of-the-community-hosting-cla).
- The register shall record: CLA status, accepting account, date, and the WG 3
  basis (N1891).

## 7 External dependencies

Repository, CLA, licensing, naming or infrastructure issues that block
submission or review shall be recorded in the register as external
dependencies and raised through the MPEG–Khronos liaison process. Known
examples: CLA acceptance; normative names with uppercase letters
([extension-development.md](extension-development.md#23-existing-names-that-do-not-follow-the-lowercase-rule));
validator contribution licensing.

## 8 Pull-request rules

| Pull request type | Content | Rule source |
| --- | --- | --- |
| Prefix | `vendors/MPEG.txt` only | vendors/README.md Step 1 |
| Migration | All migrated Edition 1 extensions in one PR | vendors/README.md "Migrating" step 6 |
| New extensions | One or more new extensions; no updates mixed in | vendors/README.md "PR rules" |
| Update | Exactly one existing extension | vendors/README.md "PR rules" |

MPEG batching for new extensions: one pull request per feature is the default;
technically inseparable extensions (e.g. MPEG_haptic and MPEG_haptic_material)
go together. Several features of the same edition or amendment may be batched
when WG 3 leadership so decides. An extension shall not be submitted in a
naming form that differs from the normative name (clause 7).

Each pull request description shall state: extension name(s); edition,
amendment and ISO stage; MPEG source tag and commit; legacy KhronosGroup/glTF
pull request, if any; licence status; link to hosted sample assets and viewer.

## 9 Legacy KhronosGroup/glTF pull requests

Second-edition and Amd 1 extensions were submitted to KhronosGroup/glTF before
glTF-Community existed. These pull requests:

- remain historical references until Khronos and MPEG decide otherwise; they
  shall not be represented as glTF-Community submissions;
- shall not be closed by MPEG on its own initiative;
- receive a comment pointing to the successor glTF-Community pull request only
  after that comment is approved by WG 3 leadership;
- are recorded in the register with their disposition (open / closed /
  superseded by glTF-Community #n).

| KhronosGroup/glTF PR | Title (as on GitHub) | State observed 2026-12-10 |
| --- | --- | --- |
| #2501 | Add MPEG_anchor extension | closed, not merged |
| #2502 | Add MPEG_haptic and MPEG_haptic_material extensions | open |
| #2503 | Add MPEG_interactivity extension | open |
| #2535 | Add MPEG_primitive_V3C | open |
| #2536 | Add MPEG_sampler_ycbcr | open |
| #2554 | Add MPEG_material_stereo | open |
| #2573 | Add MPEG Gaussian Splats extension | open |
| #2574 | Add MPEG_node_avatar | open |
| #2575 | Add MPEG_anchor | open |
| #2576 | Add MPEG lighting extensions | open |

The register is authoritative for current state.

## 10 After merge

1. Record the glTF-Community pull request and merged location in the register.
2. Mark superseded MPEG material and legacy pull requests per clause 9.
3. For migrated extensions, notify KhronosGroup/glTF (clause 5 step 8).
4. Report prefix registration, CLA status, pull requests and blockers at the
   next WG 3 meeting (use [templates/meeting-report.md](../templates/meeting-report.md)).
