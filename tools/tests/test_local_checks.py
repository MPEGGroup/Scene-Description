# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""tools/local_checks.py runs what the required CI job runs (docs/local-validation.md). No network access.

    python -I -m unittest discover -s tools/tests -v
"""
import re
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import local_checks  # noqa: E402


def ci_commands():
    """Every `python -I ...` command of the required CI job, with shell variables replaced by '{base}'/'{out}'."""
    text = (ROOT / ".github/workflows/reusable-checks.yml").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"python -I (?!-m pip)([^\n|;&]+)", text):
        args = m.group(1).strip().split()
        out.append([("{base}" if "$BASE" in x else x.strip('"')) for x in args])
    return out


class LocalChecks(unittest.TestCase):
    def test_every_ci_check_runs_locally(self):
        local = [args for _name, args in local_checks.CHECKS]
        for cmd in ci_commands():
            if cmd[:2] == ["tools/registry_report.py", "--out"]:
                continue  # the status-page comparison, done by status_pages_current()
            with self.subTest(cmd=" ".join(cmd)):
                self.assertIn(cmd, local)

    def test_no_local_check_that_ci_does_not_run(self):
        ci = ci_commands()
        for _name, args in local_checks.CHECKS:
            with self.subTest(cmd=" ".join(args)):
                self.assertIn(args, ci)

    def test_status_page_comparison_is_in_ci(self):
        self.assertIn(["tools/registry_report.py", "--out", "$RUNNER_TEMP/status"], ci_commands())

    def test_pinned_requirements(self):
        for name in ("requirements.txt", "requirements-workflows.txt"):
            with self.subTest(name=name):
                lines = [x.strip() for x in (TOOLS / name).read_text(encoding="utf-8").splitlines()
                         if x.strip() and not x.startswith("#")]
                self.assertTrue(lines)
                for x in lines:
                    self.assertRegex(x, r"^[A-Za-z0-9_.\-\[\]]+==[0-9][0-9A-Za-z.\-]*$", x)


if __name__ == "__main__":
    unittest.main()
