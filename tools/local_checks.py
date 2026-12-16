#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Run the checks of the required CI job locally (docs/local-validation.md).

  python -I tools/local_checks.py [--base REV] [--workflows] [--keep-going]

--base      baseline of the change for the licence-metadata (REUSE) and format checks; default: the merge base
            of HEAD and origin/main. Git sees tracked files only: `git add` new files first.
--workflows also run actionlint and zizmor (offline) on the workflow files changed since the baseline
            (tools/requirements-workflows.txt); a missing linter is a failure then.

The list below mirrors .github/workflows/reusable-checks.yml; a unit test keeps them in step. Nothing is
written to the repository and nothing is sent anywhere.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-I"]
PYTHON_VERSION = "3.13"  # the CI job's Python (a unit test compares it with reusable-checks.yml)
# (name, arguments after "python -I"); "{base}" is replaced by the baseline.
CHECKS = [
    ("Unit tests", ["-m", "unittest", "discover", "-s", "tools/tests"]),
    ("Registry validation", ["tools/registry_report.py", "--check"]),
    ("Lifecycle status consistency", ["tools/lifecycle.py", "check"]),
    ("Dependency checks", ["tools/deps_check.py"]),
    ("Schema and example validation", ["tools/schema_check.py"]),
    ("Publication eligibility (public rules)", ["tools/publication_check.py"]),
    ("Licence metadata (REUSE; files of the change)", ["tools/check_reuse.py", "--base", "{base}"]),
    ("Text format (files of the change)", ["tools/check_format.py", "--base", "{base}"]),
    ("Generated view: dashboard", ["tools/dashboard.py", "--check"]),
    ("Generated view: traceability", ["tools/traceability.py", "--check"]),
    ("Generated views: extensions, gaps, implementations, Khronos status, repositories", ["tools/environment.py", "--check"]),
    ("Generated view: extension owners", ["tools/contributors.py", "--check"]),
]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout.strip()


def status_pages_current():
    """The status-page step of the CI job: regenerate and compare, ignoring the 'Generated <date>' lines."""
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run(PY + ["tools/registry_report.py", "--out", t], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            return False, r.stdout + r.stderr
        stale = []
        for f in sorted(Path(t).glob("*.md")):
            old = ROOT / "docs/status" / f.name

            def body(p):
                return [x for x in p.read_text(encoding="utf-8").splitlines() if not x.startswith("Generated ")
                        or not x[10:11].isdigit()] if p.exists() else None
            if body(f) != body(old):
                stale.append(f"docs/status/{f.name} is stale; run tools/registry_report.py")
        return not stale, "\n".join(stale)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base")
    ap.add_argument("--workflows", action="store_true")
    ap.add_argument("--keep-going", action="store_true", help="run every check even after a failure")
    a = ap.parse_args(argv)
    try:
        base = git("rev-parse", "--verify", "--quiet", (a.base or git("merge-base", "HEAD", "origin/main")) + "^{commit}")
        head = git("rev-parse", "HEAD")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"git failed ({e}): run inside a clone of the repository, and give a --base that exists "
              "(for example after `git fetch upstream`)")
        return 2
    if f"{sys.version_info.major}.{sys.version_info.minor}" != PYTHON_VERSION:
        print(f"note: CI uses Python {PYTHON_VERSION}; this is {sys.version.split()[0]}")
    if git("status", "--porcelain"):
        print("note: uncommitted changes: the checks read files on disk, but the format check sees only files "
              "known to git (git add new files)")
    results = []
    for name, args in CHECKS:
        if "{base}" in args and git("rev-parse", base) == head:
            results.append((name, None, "skipped: the baseline equals HEAD (nothing committed on this branch)"))
            continue
        r = subprocess.run(PY + [x.replace("{base}", base) for x in args], cwd=ROOT, capture_output=True, text=True)
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-3:])
        results.append((name, r.returncode == 0, tail))
        print(f"{'PASS' if r.returncode == 0 else 'FAIL'}  {name}", flush=True)
        if r.returncode and not a.keep_going:
            break
    else:
        ok, detail = status_pages_current()
        results.append(("Generated view: status pages", ok, detail))
        print(f"{'PASS' if ok else 'FAIL'}  Generated view: status pages")
        changed_wf = [f for f in git("-c", "core.quotePath=false", "diff", "--name-only", "--diff-filter=d",
                                     f"{base}...HEAD", "--", ".github/workflows/").splitlines()
                      if f.endswith((".yml", ".yaml"))]
        if a.workflows:
            for tool, args in (("actionlint", changed_wf), ("zizmor", ["--offline", *changed_wf])):
                exe = shutil.which(tool) or shutil.which(tool, path=str(Path(sys.executable).parent))
                if not changed_wf:
                    results.append((tool, None, "skipped: no workflow file changed since the baseline"))
                    continue
                if not exe:
                    results.append((tool, False, f"{tool} is not installed: python -m pip install -r "
                                                 "tools/requirements-workflows.txt"))
                    print(f"FAIL  {tool} (not installed)")
                    continue
                r = subprocess.run([exe, *args], cwd=ROOT, capture_output=True, text=True)
                results.append((tool, r.returncode == 0, "\n".join((r.stdout + r.stderr).strip().splitlines()[-5:])))
                print(f"{'PASS' if r.returncode == 0 else 'FAIL'}  {tool}")
    print()
    for name, ok, detail in results:
        if ok is not True and detail:
            print(f"[{'skipped' if ok is None else 'FAIL'}] {name}\n{detail}\n")
    failed = [n for n, ok, _ in results if ok is False]
    skipped = [n for n, ok, _ in results if ok is None]
    print(f"local checks against base {base[:12]}: {len(results) - len(failed) - len(skipped)} passed, "
          f"{len(skipped)} skipped, {len(failed)} failed" + (f" ({', '.join(failed)})" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
