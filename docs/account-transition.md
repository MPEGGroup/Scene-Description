<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Transition to the official WG 3 GitHub identity

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

Back to [PROCEDURES.md](../PROCEDURES.md).

## 1 Purpose and identities

| Identity | Role | Constraints |
| --- | --- | --- |
| `haudiobe` | Temporary technical-preparation identity. Opened the legacy KhronosGroup/glTF pull requests and prepares branches. | Shall not accept the Khronos Community Hosting CLA. Shall not open pull requests in KhronosGroup/glTF-Community. |
| `mpeg-systems` | Official WG 3 GitHub identity (created), with the role mailbox `wg3@mpeg.expert`. Submission fork: `mpeg-systems/glTF-Community`. | Operated by the repository submitter; CLA accepted through it by the authorized representative. |

The basis for submission is the WG 3 statement in N1891 (see
[khronos-submission.md](khronos-submission.md#1-basis)).

## 2 Account creation

1. The account shall be created by an authorized MPEG representative
   designated by WG 3 leadership.
2. The account type shall be decided before creation (clause 4).
3. The account e-mail shall be the role mailbox `wg3@mpeg.expert`. If the
   mailbox is not yet available, WG 3 leadership shall decide whether to wait
   or to use an interim role mailbox controlled by at least two officers and
   switch once the role mailbox is verified. A personal mailbox shall not be
   the only verified address.
4. The mailbox shall be verified on GitHub when available; the interim address
   is then removed.
5. Profile: name "ISO/IEC JTC 1/SC 29/WG 3 (MPEG Systems)" or as decided; a
   link to this repository; no personal data.

## 3 Account security

1. Two-factor authentication shall be enabled before any other action.
2. At least two hardware security keys (passkeys/WebAuthn) shall be
   registered and held by different officers.
3. Recovery codes shall be stored offline by at least two officers, separately
   from the keys.
4. A record of who holds which key and recovery-code copy shall be kept by
   WG 3 leadership, not in a public repository.
5. Personal access tokens, if needed, shall be fine-grained, scoped to the
   minimum repositories, time-limited and recorded.
6. Credentials shall be rotated on any change of officers (clause 9).

## 4 Organization membership versus personal account

- A GitHub organization cannot open pull requests or accept a CLA; a user
  account is required for that. GitHub usernames and organization names share
  one namespace, so `mpeg-systems` can be one or the other, not both.
- Recommended: `mpeg-systems` is a user account operated as a role ("machine")
  account by the repository submitter, with the CLA accepted by the authorized
  representative. Whether this is consistent with GitHub's terms for machine
  accounts shall be confirmed before creation.
- `mpeg-systems` may be added to the MPEGGroup organization with the minimum
  permissions needed. Personal accounts of officers remain separate and shall
  not accept the CLA on behalf of WG 3.

## 5 Fork

1. Fork KhronosGroup/glTF-Community under `mpeg-systems`.
2. Keep the fork's `main` equal to upstream; submission branches are created
   from upstream `main` at the time of submission.

## 6 Transferring prepared branches

1. What is pushed to the `mpeg-systems` fork is a **submission branch**: one new commit on the current upstream `main` whose tree is identical to the prepared and validated commit, authored by the organisational identity (see [submission-approval-gate.md](submission-approval-gate.md) clause 3). Submission branches are transferred by `git push` or by a `git bundle` verified with `git bundle verify`.
2. Prepared (development) branches are kept unchanged as the record. They are never rebased, squashed, amended, filtered or force-pushed, and they are not pushed to a public repository. If they are archived, it is as internal bundles.
3. Commits carry `Co-Authored-By` trailers only for the persons or tools that actually co-authored them; AI assistance is recorded with `Co-Authored-By`, `AI-Model` and `AI-Session` trailers (glTF-Community PROVENANCE.md).
4. Because every submission commit is authored by the organisational identity, the glTF-Community CLA check sees only that author. Before the first push, the submitter confirms that the author address is a verified address of `mpeg-systems`.
5. Branch tips are recorded in the register (commit ID) before and after
   transfer.

## 7 CLA acceptance and order of submissions

1. The first pull request of `mpeg-systems` is the prefix registration
   ([khronos-submission.md](khronos-submission.md#4-prefix-registration)).
   The CLA request it triggers is completed by the authorized representative
   after confirming the Submitter entity (CLA §1.2, §3.1).
2. Then, in order: Edition 1 migration pull request; new-extension pull
   requests (batched per [khronos-submission.md](khronos-submission.md#8-pull-request-rules));
   single-extension update pull requests.
3. CLA status, accepting account, date and WG 3 basis are recorded in the
   register.

## 8 Historical KhronosGroup/glTF pull requests

Pull requests opened by `haudiobe` in KhronosGroup/glTF remain open until
Khronos and MPEG decide on their disposition. A comment pointing to the
successor glTF-Community pull request is added only when approved by WG 3
leadership. See [khronos-submission.md](khronos-submission.md#9-legacy-khronosgroupgltf-pull-requests).

## 9 Continuity

1. On a change of officers, recovery codes are regenerated and keys of
   departing officers removed; the new holders are recorded.
2. The account's e-mail remains the role mailbox; no personal address is
   added as primary.
3. A completed CLA stays with the account; the register records who accepted
   it and on whose behalf.
4. The `haudiobe` identity is retired from MPEG submission work once the
   transition is complete; this is recorded in the register.
