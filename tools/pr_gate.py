#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Pull request quality gate.

  PR_GATE_REVIEWS=reviews.jsonl PR_GATE_LIVE=pr.json python -I tools/pr_gate.py --event "$GITHUB_EVENT_PATH" [--base SHA --head SHA] [--out result.json]
  python -I tools/pr_gate.py --base BASE --head HEAD --body-file body.md --labels a,b --reviews reviews.jsonl

Checks:
1. The pull request description has a summary, an MPEG basis and the ticked publication confirmation.
2. Every lifecycle stage change in registry/extensions.yaml is an allowed transition
   (tools/lifecycle.py rules evaluated on the head version of the entry).
3. Consequential changes are listed with the role that must approve them: stage changes,
   new approval records, publication eligibility changes, procedure and lifecycle-model
   changes, automation changes. A change of procedure pages that the diff shows to be only external
   link targets, spelling or (informative pages) wording is in the editorial class: the approver role is
   the register maintainer, not WG 3 (docs/automation.md#editorial-changes); mixed changes stay strict.
   If there are any, the label 'human-approval:confirmed'
   must be set (read from the API when the gate runs) AND the latest review of an approver listed
   in .github/approvers.yml (read from the trusted base; matched by account id) must be on the
   full head SHA under test, contain the line 'human-approval:confirmed', and not be edited by
   anyone else; own pull requests only if the trusted list allows self-confirmation. A push, a
   later review by the approver or a dismissal therefore invalidates the confirmation; missing or
   incomplete review data fails closed (docs/automation.md#human-gates).
   Branch protection and CODEOWNERS review complete the gate (docs/automation.md#repository-settings-for-the-deployment).
4. No restricted record file is part of the change.
The gate never approves, merges or labels anything itself.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lifecycle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CONFIRM_LABEL = "human-approval:confirmed"
PUBLICATION_BOX = re.compile(r"^- \[[xX]\] .*eligible for publication", re.M | re.I)
PROCEDURE_PATHS = ("PROCEDURES.md", "CONTRIBUTING.md", "docs/", "registry/lifecycle.yaml", "registry/requirements.yaml",
                   "registry/milestones.yaml", "registry/schema/", ".github/ISSUE_TEMPLATE/", ".github/labels.yml",
                   ".github/project.yml", ".github/PULL_REQUEST_TEMPLATE")
AUTOMATION_PATHS = (".github/workflows/", "tools/", ".github/CODEOWNERS", ".github/approvers.yml", ".github/dependabot", ".pre-commit-config.yaml")
KNOWN_TOP = {"registry", "docs", "tools", ".github", "site", "templates", "migration", "LICENSES", "Related work",
             "README.md", "PROCEDURES.md", "CONTRIBUTING.md", "REUSE.toml", ".gitignore", ".gitattributes"}
TRUSTED_MODEL = ROOT / "registry/lifecycle.yaml"  # the model next to this tool: the base tip in CI (trusted checkout)
TRUSTED_APPROVERS = ROOT / ".github/approvers.yml"  # likewise from the trusted base, never from the pull request
CONFIRM_LINE = re.compile(r"^ {0,3}human-approval:confirmed[ \t]*$", re.M)  # 4+ spaces: indented code
BINDING_STATES = {"COMMENTED", "APPROVED"}
MAX_BODY = 20000  # characters of the PR description that are checked
# Generated views: whole files written by a generator from the register and compared by its --check in the
# required CI job, so a hand edit fails CI. They are not procedure pages even though they live under docs/;
# a change of their generator (tools/) or form stays consequential. docs/dashboard.md is only partly
# generated (one marked section) and stays a procedure page.
GENERATED = ("docs/status/", "site/", "docs/traceability.md", "docs/contributors.md", "docs/extensions/",
             "docs/gaps.md", "docs/implementations.md", "docs/khronos-status.md", "docs/repositories.md")
# Generator and the --check command of the required CI job that verifies each generated view.
GENERATED_BY = {"docs/status/": "registry_report.py", "site/": "dashboard.py", "docs/traceability.md": "traceability.py",
                "docs/contributors.md": "contributors.py", "docs/extensions/": "environment.py",
                "docs/gaps.md": "environment.py", "docs/implementations.md": "environment.py",
                "docs/khronos-status.md": "environment.py", "docs/repositories.md": "environment.py"}
# Editorial class (docs/automation.md#editorial-changes). A change of a procedure page is editorial only if the
# gate itself finds, in the diff, that every changed line was edited in place and changes nothing but
# (a) the target of an external link, (b) spelling (word for word, one letter or one swap of neighbouring
# letters per word) or, on the informative pages listed here only, (c) the wording of link text and
# descriptions. A protected word on either side of any change (also inside hyphenated words and
# contractions), a non-ASCII or markup character in a change, a change of indentation, an added or removed
# line, a new, deleted, renamed or binary file, a changed relative or repository-internal link, an over-long
# line, or any file the rule cannot read keeps the strict class. Editorial changes still need the label and
# the exact-head confirmation of an approver; what changes is the role the summary names (maintainer review
# instead of a WG 3 decision via the BoG chair). The gate does not tie approvers to roles.
EDITORIAL_MARKDOWN = ("docs/", "CONTRIBUTING.md", "PROCEDURES.md")  # .md files only; forms and registry/ stay strict
INFORMATIVE_PAGES = ("docs/ecosystem.md", "docs/liaison-history.md")  # describe external parties; no procedure
EDITORIAL_MAX_LINES = 10  # changed lines per file
EDITORIAL_MAX_TOKENS = 16  # changed words per line (wording rule)
EDITORIAL_MAX_LINE = 2000  # characters per changed line (bounds the cost of the rule)
EDITORIAL_MAX_FILES = 20  # pages per pull request
EDITORIAL_MAX_WORD = 64  # characters per word compared by the spelling rule
EDITORIAL_ROLE = "register-maintainer (maintainer review; no WG 3 decision needed)"
EDITORIAL_NOTE = ("editorial is a preliminary, automated classification: it does not establish that the meaning is "
                  "unchanged. The reviewing maintainer escalates any potentially consequential change to the strict "
                  "class (docs/automation.md#editorial-changes)")
PROTECTED = re.compile(
    r"^(must|shall|should|may|might|can|cannot|could|would|will|need|needs|required?|requires|requirements?|mandatory|"
    r"optional|recommended|not|no|non|none|never|neither|nor|only|except|unless|all|any|every|each|always|"
    r"forbidden|prohibited|allow|allowed|allows|permitted|approv\w*|decid\w*|decision\w*|normative\w*|informative|"
    r"authoritative|conformance|conforming|reference|wg|wg3|sc|jtc|iso|iec|mpeg|khronos|n\d+|m\d+|stage\w*|"
    r"proposed|adopted|draft\w*|published|publication|publish\w*|eligib\w*|withdrawn|deprecated|obsolete|"
    r"grandfather\w*|restricted|confidential|licen[cs]\w*|copyright\w*|cla|spdx|patent\w*|ipr|status|blocked|gate\w*|"
    r"label\w*|confirm\w*|human-approval|merge\w*|owner\w*|coordinator\w*|chair\w*|maintainer\w*|role\w*|"
    r"valid|invalid|trusted|untrusted|true|false|yes|include\w*|exclude\w*|increase\w*|decrease\w*|"
    r"more|less|most|least|fewer|few|many|several|before|after|earlier|later|first|last|minimum|maximum|"
    r"majority|minority|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|"
    r"hundred|thousand|once|twice|half|double|single|multiple|"
    # connectives and verbs whose one-letter neighbours change the meaning (than/then, from/form, affect/effect)
    r"if|when|then|than|here|there|where|whether|either|ever|even|now|also|from|form|affect\w*|effect\w*|"
    r"accept\w*|reject\w*|pass|passed|past|fail\w*|fall\w*|open|opened|close|closed|start\w*|end|ends|ended|"
    # quantity, identity and status words with one-letter neighbours (same/some/sole, adopt/adapt, vote/note)
    r"some|same|sole|both|other|others|adopt\w*|consent\w*|present\w*|prevent\w*|vote\w*|elect\w*|select\w*|"
    r"binding|public|private|internal|external|official\w*|endorse\w*|certif\w*|conformant|sponsor\w*|partner\w*|"
    r"annual\w*|annul\w*|early|yearly|synchronous|asynchronous|record|records|"
    r"(mpeg|khr|ext|ext_)_\w*|\d+(\.\d+)+)$", re.I)
URL = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|<(https?://[^>\s]+)>|(https?://[^\s)\]>|]+)")
SAFE_URL = re.compile(r"^https?://[A-Za-z0-9.-]+(?::[0-9]{1,5})?(?:[/?#][A-Za-z0-9._%/?#=&+:@-]*)?$")
INTERNAL_HOSTS = {"github.com", "www.github.com", "api.github.com", "raw.githubusercontent.com", "codeload.github.com",
                  "gist.github.com", "objects.githubusercontent.com"}
INTERNAL_OWNERS = {"mpeggroup", "khronosgroup"}
MARKUP = set("<>`*_~|\\[]!#=")
# Characters that split a line for str.splitlines() or a terminal but not for git: never part of an editorial change.
LINE_BREAKING = re.compile("[\x00-\x08\x0a-\x1f\x7f\x85\u2028\u2029]")
TOKEN = re.compile(r"\w[\w'-]*|[^\w\s]")


def edit_distance(a, b, cap=2):
    """Optimal string alignment distance (a swap of neighbouring letters counts as one edit), stopping at `cap`."""
    if abs(len(a) - len(b)) >= cap or max(len(a), len(b)) > EDITORIAL_MAX_WORD:
        return cap
    d = [list(range(len(b) + 1))]
    for i in range(1, len(a) + 1):
        d.append([i] + [0] * len(b))
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return min(d[-1][-1], cap)


def internal_link(url):
    """True for links into this repository, its site, or the MPEG and Khronos GitHub organisations."""
    try:
        parts = urllib.parse.urlsplit(url)
        host = (parts.hostname or "").lower()
    except ValueError:
        return True
    owner = parts.path.strip("/").split("/")[0].lower()
    return host.endswith(".github.io") and host.split(".")[0] in INTERNAL_OWNERS or (
        host in INTERNAL_HOSTS and owner in INTERNAL_OWNERS)


def split_urls(line):
    """(text with each link target replaced by a placeholder, [targets])."""
    targets = []

    def keep(m):
        targets.append(next(g for g in m.groups() if g))
        return m.group(0).replace(targets[-1], "\x00", 1)
    return URL.sub(keep, line), targets


def protected(word):
    """A protected word, also as a part of a hyphenated word or a contraction ("non-binding", "isn't")."""
    if re.search(r"n['’]t$", word, re.I):
        return True
    return any(PROTECTED.match(p) for p in [word, *re.split(r"[-'’_]", word)] if p)


def editorial_line(old, new, informative):
    """None if `old` -> `new` is an editorial edit, else the reason it is not."""
    if max(len(old), len(new)) > EDITORIAL_MAX_LINE:
        return f"line longer than {EDITORIAL_MAX_LINE} characters"
    if old[:len(old) - len(old.lstrip())] != new[:len(new) - len(new.lstrip())]:
        return "indentation changed"
    t_old, u_old = split_urls(old)
    t_new, u_new = split_urls(new)
    if len(u_old) != len(u_new):
        return "a link was added or removed"
    for a, b in zip(u_old, u_new):
        if a == b:
            continue
        if not (re.match(r"https?://", a, re.I) and SAFE_URL.match(b)) or internal_link(a) or internal_link(b):
            return f"a relative, repository-internal or unusual link target changed ({a[:60]})"
    wa, wb = TOKEN.findall(t_old), TOKEN.findall(t_new)
    if wa == wb and t_old != t_new:
        return "whitespace in the line changed"
    changed = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        rem, add = wa[i1:i2], wb[j1:j2]
        for w in rem + add:
            if not w.isascii():
                return f"non-ASCII character in a changed word: {w[:40]!r}"
            if protected(w):
                return f"protected word changed: {w[:40]!r}"
            if w in MARKUP or "_" in w or "\x00" in w:  # "_" inside a word: emphasis or an identifier
                return f"markup or identifier changed: {w!r}"
        spelling = (op == "replace" and len(rem) == len(add)
                    and all(not re.search(r"\d", x + y) and len(x) >= 3 and edit_distance(x.lower(), y.lower()) <= 1
                            for x, y in zip(rem, add)))
        if not spelling and not informative:
            return "wording changed beyond spelling (only allowed on the informative pages)"
        changed += rem + add
        if len(changed) > 2 * EDITORIAL_MAX_TOKENS:
            return "too many words changed in one line"
    return None


def editorial_file(root, base, head, path):
    """None if every change of `path` between the merge base and `head` is editorial, else the reason."""
    if not (path.endswith(".md") and path.startswith(EDITORIAL_MARKDOWN)):
        return "not a Markdown page covered by the editorial rule"
    opts = ["--literal-pathspecs", "-c", "core.quotePath=false", "diff", "--no-renames", "--no-ext-diff", "--no-textconv"]
    try:
        status = git(root, *opts, "--name-status", f"{base}...{head}", "--", path).split("\t")[0].strip()
        diff = git(root, *opts, "--no-color", "-U0", f"{base}...{head}", "--", path)
    except (subprocess.CalledProcessError, UnicodeDecodeError):
        return "the diff could not be read"
    if status != "M":
        return "file added, deleted or renamed"
    hunks, cur = [], None
    for line in diff.split("\n"):  # git's line ends only: splitlines() would also split at \f, \x1c, \u2028 ...
        if LINE_BREAKING.search(line[:-1] if line.endswith("\r") else line):
            return "control or line-separator character in the diff"
        if line.startswith("@@"):
            cur = ([], [])
            hunks.append(cur)
        elif cur is None:
            if line.startswith(("Binary files", "old mode", "new mode", "GIT binary patch")):
                return "binary or mode change"
        elif line.startswith("-"):
            cur[0].append(line[1:])
        elif line.startswith("+"):
            cur[1].append(line[1:])
        elif line and not line.startswith("\\ "):  # "\ No newline at end of file"; anything else is not understood
            return "unexpected line in the diff"
    if not hunks:
        return "no textual change found"
    if any(len(rem) != len(add) for rem, add in hunks):
        return "lines added or removed (only in-place edits are editorial)"
    if sum(len(rem) for rem, _add in hunks) > EDITORIAL_MAX_LINES:
        return f"more than {EDITORIAL_MAX_LINES} changed lines"
    for rem, add in hunks:
        for a, b in zip(rem, add):
            why = editorial_line(a.rstrip("\r"), b.rstrip("\r"), informative=path in INFORMATIVE_PAGES)
            if why:
                return why
    return None


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout.decode("utf-8")


def changed_files(root, base, head):
    return [p for p in git(root, "-c", "core.quotePath=false", "diff", "--no-renames", "--name-only",
                           f"{base}...{head}").splitlines() if p]


def registry_at(root, rev):
    try:
        return yaml.safe_load(git(root, "show", f"{rev}:registry/extensions.yaml"))
    except subprocess.CalledProcessError:
        return {"extensions": []}


def md_safe(s):
    """Plain single-line text for the job summary: register content must not inject markup."""
    s = re.sub(r"\s+", " ", str(s))
    return re.sub(r"([\\`*_\[\]()!<>|#~])", r"\\\1", s)


def section(body, title):
    m = re.search(rf"^##\s+{re.escape(title)}\s*$(.*?)(?=^##\s|\Z)", body or "", re.M | re.S)
    if not m:
        return None
    return strip_comments(m.group(1)).strip()


def strip_comments(s):
    """Remove HTML comments in linear time (an unterminated comment runs to the end)."""
    out, i = [], 0
    while True:
        j = s.find("<!--", i)
        if j < 0:
            out.append(s[i:])
            break
        out.append(s[i:j])
        k = s.find("-->", j + 4)
        if k < 0:
            break
        i = k + 3
    return "".join(out)


def registry_changes(base_doc, head_doc, model):
    """(problems, consequential) from comparing the register at base and head."""
    problems, cons = [], []
    base = {e["id"]: e for e in base_doc.get("extensions", [])}
    for e in head_doc.get("extensions", []):
        b = base.get(e["id"])
        tag = f"entry {e['id']}"
        lc, blc = e.get("lifecycle") or {}, (b or {}).get("lifecycle") or {}
        if b is not None and e == b:
            continue
        # every added or changed entry must be consistent under the trusted model (fails closed)
        problems += [f"{x}" for x in lifecycle.check_entry(e, model)]
        g, bg_ = lc.get("grandfathered"), blc.get("grandfathered")
        if g and g != bg_ and not (isinstance(g, dict) and lifecycle.valid_record(g.get("decision"))):
            problems.append(f"{tag}: grandfathering record added or changed without a WG 3 decision reference "
                            "(grandfathered.decision); grandfathering waives requirements")
        if b is None or not blc.get("stage"):
            # new, renumbered or newly tracked entry: no base stage to move from, so it is judged as a whole
            cons.append((f"{tag}: new or newly tracked register entry at stage {lc.get('stage')}", "register-maintainer"))
            if lc.get("stage") not in (None, "proposed"):
                cons.append((f"{tag}: enters the register beyond 'proposed': check the approval records", "wg3 (via the BoG chair)"))
            continue
        if lc.get("stage") != blc.get("stage"):
            probe = json.loads(json.dumps(e))
            probe["lifecycle"]["stage"] = blc["stage"]
            ok, reasons = lifecycle.transition(probe, model, lc.get("stage"))
            bi, hi = model.index(blc["stage"]), model.index(lc.get("stage"))
            if ok and bi is not None and hi is not None and hi < bi:
                old_keys = {(a.get("gate"), a.get("record"), a.get("for_transition")) for a in blc.get("approvals") or []}
                fresh = [a for a in lc.get("approvals") or []
                         if a.get("for_transition") == lc.get("stage") and (a.get("gate"), a.get("record"), a.get("for_transition")) not in old_keys]
                if not fresh:
                    ok, reasons = False, ["a backward move needs a WG 3 decision recorded in this pull request"]
            if not ok:
                problems.append(f"{tag}: transition {blc['stage']} -> {lc.get('stage')} not allowed: " + "; ".join(reasons))
            cons.append((f"{tag}: stage {blc['stage']} -> {lc.get('stage')}", "role of the gate for that stage (docs/lifecycle.md)"))
        old = {(a.get("gate"), a.get("record")) for a in blc.get("approvals") or []}
        new = {(a.get("gate"), a.get("record")) for a in lc.get("approvals") or []}
        for gate, _rec in sorted(new - old, key=str):
            role = model.approvals.get(gate, {}).get("role", "unknown")
            cons.append((f"{tag}: new approval record for gate {gate}", role))
        for gate, _rec in sorted(old - new, key=str):
            cons.append((f"{tag}: approval record for gate {gate} removed or changed", "wg3 (via the BoG chair)"))
        if lc.get("grandfathered") != blc.get("grandfathered"):
            cons.append((f"{tag}: grandfathering record changed (waives requirements)", "wg3 (via the BoG chair)"))
        if lc.get("checklist") != blc.get("checklist"):
            cons.append((f"{tag}: checklist evidence changed", "extension-coordinator"))
        if e.get("publication") != b.get("publication"):
            cons.append((f"{tag}: publication eligibility changed", "gate-approver"))
        if lc.get("blocked") != blc.get("blocked"):
            cons.append((f"{tag}: blocked state changed", "extension-coordinator"))
    head_ids = {e["id"] for e in head_doc.get("extensions", [])}
    for i in base:
        if i not in head_ids:
            cons.append((f"entry {i}: removed from the public register (or renumbered)", "register-maintainer"))
    return problems, cons


def load_approvers(path=TRUSTED_APPROVERS):
    """{"ids": {GitHub account id: login}, "self_confirmation": bool} from the trusted list.

    Approvers are matched by numeric account id (a login can be renamed and re-registered); entries without an
    integer id are ignored. A missing or unreadable file gives no approvers (fails closed)."""
    try:
        doc = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        doc = {}
    ids = {a["id"]: str(a.get("login") or a["id"]) for a in doc.get("approvers", []) or []
           if isinstance(a, dict) and type(a.get("id")) is int}
    return {"ids": ids, "self_confirmation": doc.get("self_confirmation") is True}


REVIEW_KEYS = {"id", "login", "user_id", "commit_id", "state", "body", "submitted_at", "editor", "edited_at"}


def parse_reviews(text):
    """Reviews from the workflow's JSON lines, or None if any line is unreadable or incomplete (fails closed)."""
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            return None
        if (not isinstance(r, dict) or not REVIEW_KEYS <= set(r) or type(r["id"]) is not int
                or not isinstance(r["state"], str) or not (r["user_id"] is None or type(r["user_id"]) is int)
                or not (r["submitted_at"] is None or isinstance(r["submitted_at"], str))):
            return None
        out.append(r)
    return out


def confirms(body):
    """True if the review text has the confirmation line outside code blocks, indented code and HTML comments."""
    text = (body or "").replace("\r\n", "\n")
    text = re.sub(r"<!--.*?(-->|$)", "", text, flags=re.S)
    text = re.sub(r"^ {0,3}(```|~~~).*?(^ {0,3}\1[^\n]*$|\Z)", "", text, flags=re.S | re.M)
    return bool(CONFIRM_LINE.search(text))


def binding_reviews(reviews, head, approvers, author_id=None):
    """Logins of approvers whose latest submitted review confirms exactly `head`.

    Per approver (matched by account id), only the latest submitted review counts (GitHub's submitted_at, then
    id). It confirms if its state is COMMENTED or APPROVED, it is on the full head SHA, its text has the
    confirmation line, and nobody but its author edited it (an edited review whose editor is unknown, for example
    a deleted account, does not count). Any later review by the same approver supersedes it:
    a changes request, a plain comment or a dismissed review (so dismissing a changes request does not revive an
    earlier confirmation). The author of the pull request cannot confirm it unless the trusted list allows
    self-confirmation; if the author is unknown, only self-confirmation lets a review count (fails closed)."""
    if not head or len(head) != 40:
        return set()
    latest = {}
    for r in sorted((r for r in reviews or [] if r.get("submitted_at")), key=lambda r: (r["submitted_at"], r["id"])):
        if r.get("user_id") in approvers["ids"]:
            latest[r["user_id"]] = r
    found = set()
    for uid, r in latest.items():
        editor = r.get("editor")
        unedited = editor is None and not r.get("edited_at")
        own_edit = editor is not None and str(editor).lower() == str(r.get("login") or "").lower()
        if (r.get("state") in BINDING_STATES and r.get("commit_id") == head and confirms(r.get("body"))
                and (unedited or own_edit)
                and (approvers["self_confirmation"] or (author_id is not None and uid != author_id))):
            found.add(approvers["ids"][uid])
    return found


def check(root, base, head, body, labels, reviews=None, approvers=None, live=None):
    """`live` is the pull request as the API returns it when the gate runs (head, labels, author_id): it
    replaces the labels of the event payload, which a re-run of an older run would repeat."""
    problems, cons, notes = [], [], []
    if live is not None:
        labels = list(live.get("labels") or [])
        if live.get("head") != head:
            problems.append("the pull request head changed after this run was triggered: the run for the new head "
                            "decides (fails closed)")
    if section(body, "Summary") in (None, ""):
        problems.append("description: the 'Summary' section is missing or empty")
    if section(body, "MPEG basis") in (None, ""):
        problems.append("description: the 'MPEG basis' section is missing or empty (WG 3 document, m-number or 'editorial')")
    if not PUBLICATION_BOX.search(body or ""):
        problems.append("description: the publication confirmation is not ticked")
    if not (base and head):
        problems.append("base and head commits are unknown: the change cannot be checked (fails closed)")
        files = []
    else:
        try:
            files = changed_files(root, base, head)
        except subprocess.CalledProcessError:
            problems.append("git could not compare base and head (fails closed)")
            files = []
    for f in files:
        if f.endswith((".restricted.yaml", ".restricted.json")) or "/restricted/" in f"/{f}":
            problems.append(f"{f}: restricted record files must never be committed")
    procedure = [f for f in files if f.startswith(PROCEDURE_PATHS) and not f.startswith(GENERATED)]
    if procedure:
        many = len(procedure) > EDITORIAL_MAX_FILES  # bounds the git calls; such a change is never editorial
        strict = {f: "more than %d pages changed" % EDITORIAL_MAX_FILES if many else editorial_file(root, base, head, f)
                  for f in procedure}
        strict = {f: why for f, why in strict.items() if why}
        if strict:
            cons.append(("procedure, lifecycle model, register schema or form change", "wg3 (via the BoG chair)"))
            if len(strict) < len(procedure):
                notes.append("mixed change: the editorial parts do not lower the class of the others")
            notes += [f"not editorial: {f}: {why}" for f, why in sorted(strict.items())[:10]]
        else:
            cons.append((f"editorial change of {len(procedure)} page(s) (external links, spelling, informative "
                         "wording): " + ", ".join(sorted(procedure)[:10]), EDITORIAL_ROLE))
            notes.append(EDITORIAL_NOTE)
    if any(f.startswith(AUTOMATION_PATHS) for f in files):
        cons.append(("automation or tool change: security review (docs/automation.md#security)", "register-maintainer"))
    other = sorted({f.split("/")[0] for f in files if f.split("/")[0] not in KNOWN_TOP and not f.startswith("MPEG_")})
    if other:
        cons.append((f"change outside the known repository paths ({len(other)} top-level item(s))", "register-maintainer"))
    if "registry/extensions.yaml" in files:
        # Compare from the merge base (changes made on main after branching are not this PR's). Transitions are
        # judged with the model next to this tool, i.e. the trusted base checkout: never with the PR's own model.
        if not TRUSTED_MODEL.exists():
            problems.append("trusted lifecycle model missing (fails closed)")
        else:
            try:
                mb = git(root, "merge-base", base, head).strip()
                model = lifecycle.Model(lifecycle.load(TRUSTED_MODEL))
                p, c = registry_changes(registry_at(root, mb), registry_at(root, head), model)
                problems += p
                cons += c
            except subprocess.CalledProcessError:
                problems.append("git could not read the register at the merge base (fails closed)")
    only_generated = files and all(f.startswith(GENERATED) for f in files)
    if only_generated:
        notes.append("only generated files changed: regenerate them from the register instead of editing")
    if cons and CONFIRM_LABEL not in labels:
        problems.append(f"consequential changes need the label '{CONFIRM_LABEL}', set by a maintainer after checking "
                        "the approval records listed below")
    if cons:
        approvers = load_approvers() if approvers is None else approvers
        if not approvers["ids"]:
            problems.append("no approvers in the trusted .github/approvers.yml: the confirmation cannot be checked "
                            "(fails closed)")
        elif reviews is None or live is None:
            problems.append("the pull request reviews or its current state are missing, unreadable or incomplete: "
                            "the confirmation cannot be checked (fails closed)")
        elif not binding_reviews(reviews, head, approvers, live.get("author_id")):
            problems.append(f"the confirmation is not bound to the head commit {(head or 'unknown')[:12]}: the latest "
                            f"review of an approver must contain the line '{CONFIRM_LABEL}' and be on this commit (a "
                            "review on an earlier commit, a later review, an edit by someone else or, unless allowed, "
                            "a confirmation of one's own pull request does not count)")
    klass = ("none" if not cons else "editorial" if all(r == EDITORIAL_ROLE for _c, r in cons) else "consequential")
    return {"problems": problems, "consequential": [{"change": c, "approver": r} for c, r in cons],
            "class": klass, "files": len(files), "notes": notes, "pass": not problems}


def summary_md(res):
    out = [f"PR quality gate: {'PASS' if res['pass'] else 'FAIL'} ({res['files']} changed files; class: "
           f"{res.get('class', 'none')})"]
    out += [f"- problem: {md_safe(p)}" for p in res["problems"]]
    if res["consequential"]:
        out.append("Human approvals required before merge:")
        out += [f"- {md_safe(c['change'])} -> {md_safe(c['approver'])}" for c in res["consequential"]]
    out += [f"- note: {md_safe(n)}" for n in res["notes"]]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--event", type=Path)
    ap.add_argument("--base")
    ap.add_argument("--head")
    ap.add_argument("--body-file", type=Path)
    ap.add_argument("--labels", default="")
    ap.add_argument("--reviews", type=Path, default=os.environ.get("PR_GATE_REVIEWS") or None,
                    help="pull request reviews, one JSON object per line: login, commit_id, state, body (the workflow "
                    "fetches them read-only and passes the file in PR_GATE_REVIEWS)")
    ap.add_argument("--live", type=Path, default=os.environ.get("PR_GATE_LIVE") or None,
                    help="the pull request as read from the API when the gate runs: head, labels, author_id (passed "
                    "in PR_GATE_LIVE by the workflow)")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--root", type=Path, default=ROOT)
    a = ap.parse_args(argv)
    body, labels, base, head = "", [], a.base, a.head
    if a.event:
        pr = json.loads(a.event.read_text(encoding="utf-8")).get("pull_request") or {}
        body = pr.get("body") or ""
        labels = [x["name"] for x in pr.get("labels", [])]
        base = base or (pr.get("base") or {}).get("sha")
        head = head or (pr.get("head") or {}).get("sha")
    if a.body_file:
        body = a.body_file.read_text(encoding="utf-8")
    if a.labels:
        labels += [x.strip() for x in a.labels.split(",") if x.strip()]
    reviews = None  # not given or unreadable: fails closed when a confirmation is needed
    if a.reviews:
        try:
            reviews = parse_reviews(a.reviews.read_text(encoding="utf-8"))
        except OSError:
            reviews = None
    live = None  # not given or unreadable: fails closed when a confirmation is needed
    if a.live:
        try:
            d = json.loads(a.live.read_text(encoding="utf-8"))
            if (isinstance(d, dict) and isinstance(d.get("head"), str) and isinstance(d.get("labels"), list)
                    and all(isinstance(x, str) for x in d["labels"]) and type(d.get("author_id")) is int):
                live = d
        except (OSError, ValueError):
            live = None
    res = check(a.root, base, head, body[:MAX_BODY], labels, reviews, live=live)
    if a.out:
        a.out.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    sys.stdout.write(summary_md(res))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
