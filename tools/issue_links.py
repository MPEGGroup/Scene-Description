#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Contextual issue links: prefilled issue forms and issue searches for one extension.

Used by tools/environment.py for the "Issues and feedback" section of every extension page. A link opens
the issue form with the title and the extension field prefilled (GitHub issue forms take field values from
query parameters named after the field id). Labels are set by the form itself, never by the link: GitHub
ignores label parameters from people without triage permission, and classification stays controlled
(docs/operations.md#issue-classification-and-the-project).
"""
from urllib.parse import quote, urlencode

REPO_URL = "https://github.com/MPEGGroup/Scene-Description"

# (template, title prefix, link text, when to use it). Every template has a field with id "extension".
CONTEXT_FORMS = [
    ("15-feedback.yml", "[Feedback] ", "Ask a question or give feedback",
     "questions, suggestions, unclear documentation"),
    ("03-technical-defect.yml", "[Defect] ", "Report a defect",
     "a schema, example, README, tool or page of this repository is wrong"),
    ("04-normative-discrepancy.yml", "[Discrepancy] ", "Report a normative discrepancy",
     "the standard, a schema and this repository disagree"),
    ("14-validator.yml", "[Validator] ", "Report a validator issue",
     "glTF-Validator support for MPEG extensions: false errors, missing checks, test files"),
    ("12-implementation-evidence.yml", "[Evidence] ", "Add implementation evidence",
     "an implementation, validator, content or demonstration exists"),
    ("08-conformance.yml", "[Conformance] ", "Contribute conformance material",
     "conformance streams, test assets or expected results"),
    ("11-test-scenario.yml", "[Test scenario] ", "Propose a test scenario",
     "content an implementation should process"),
]


def new_issue_url(template, extension=None, title_prefix=""):
    params = {"template": template}
    if title_prefix or extension:
        params["title"] = f"{title_prefix}{extension + ': ' if extension else ''}"
    if extension:
        params["extension"] = extension
    return f"{REPO_URL}/issues/new?{urlencode(params, quote_via=quote)}"


def search_url(extension, state="open"):
    """Issues that mention the extension identifier or carry its label (the label is set at triage)."""
    q = f'is:issue {"is:" + state + " " if state else ""}("{extension}" OR label:"ext:{extension}")'
    return f"{REPO_URL}/issues?{urlencode({'q': q}, quote_via=quote)}"


def extension_section(identifier, migration_issue=None):
    """Markdown lines of the 'Issues and feedback' section of an extension page."""
    out = ["## Issues and feedback", "",
           f"Questions, defects and contributions for `{identifier}` are tracked as GitHub issues in this "
           "repository (a GitHub account is needed to open one). The links open the right form with the extension "
           "already filled in. This repository is public: post only information that is eligible for publication "
           "([publication rules](../publication.md)).", "",
           f"- [Open issues for {identifier}]({search_url(identifier)}) "
           f"([all, including closed]({search_url(identifier, None)}))"]
    if migration_issue:
        out.append(f"- Khronos migration of this extension: [issue #{migration_issue}]({REPO_URL}/issues/{migration_issue})")
    out += [f"- [{text}]({new_issue_url(t, identifier, prefix)}): {why}" for t, prefix, text, why in CONTEXT_FORMS]
    out += ["- Other kinds of issue: [all forms](../feedback.md#which-form)", ""]
    return out
