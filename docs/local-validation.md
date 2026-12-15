<!--
SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Docs
-->

# Local validation

Status: PROPOSED — not yet approved by ISO/IEC JTC 1/SC 29/WG 3.

The required CI job of every pull request runs the checks below. Running them
on your own computer first saves a round trip. Running them is optional:
a pull request is checked in CI either way.

Back to [external contributions](external-contributions.md).

## 1 Install once

You need Git and Python 3.13. The CI job uses Python 3.13 on Ubuntu 24.04;
other recent Python 3 versions usually work, but 3.13 gives the same results.

All dependencies are pinned in `tools/requirements.txt`: `jsonschema`,
`referencing`, `PyYAML`, the REUSE tool (`reuse`) and `pre-commit`. Install
them into a virtual environment inside your clone. `.venv/` is not committed.
The local checks below do not use `pre-commit`. It is there for the package
validation of extension packages (`tools/mpeg_ext_validate.py
--run-precommit`, also run by the manual `package-validation.yml` workflow),
which runs the pre-commit hooks of a KhronosGroup/glTF-Community checkout.
This repository has no pre-commit configuration of its own.

Linux and macOS:

```sh
git clone https://github.com/<your-account>/Scene-Description.git
cd Scene-Description
git remote add upstream https://github.com/MPEGGroup/Scene-Description.git
python3 --version            # 3.13 recommended; use the python3.x that your system provides
python3 -m venv .venv         # Debian/Ubuntu: needs the python3-venv package
. .venv/bin/activate
python -m pip install -r tools/requirements.txt
```

Windows (PowerShell):

```powershell
git clone -c core.autocrlf=false https://github.com/<your-account>/Scene-Description.git
cd Scene-Description
git remote add upstream https://github.com/MPEGGroup/Scene-Description.git
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass   # lets this window run Activate.ps1
.venv\Scripts\Activate.ps1
python -m pip install -r tools/requirements.txt
```

`.gitattributes` keeps LF line endings on every platform for `docs/`,
`tools/`, `registry/`, `.github/`, the top-level Markdown files and the
other procedure files, whatever `core.autocrlf` says. `-c core.autocrlf=false`
on `git clone` also leaves the extension folders exactly as they are in the
repository. Save new files with LF: the format check reads files as they
are on disk.

Only if you change a file in `.github/workflows/`, also install the workflow
linters (actionlint and zizmor, pinned):

```sh
python -m pip install -r tools/requirements-workflows.txt
```

Check the installation:

```sh
python -m reuse --version
python -I tools/check_format.py --help
```

## 2 Run the checks

The licence-metadata and format checks look at the files that differ from
the baseline, as they are on disk (uncommitted edits included). The format
check sees only files known to git: `git add` new files. Both checks are
skipped until the branch has at least one commit of its own. Then run all
checks from the root of your clone:

```sh
git fetch upstream
python -I tools/local_checks.py --base upstream/main
```

`tools/local_checks.py` runs the same commands as the
required CI job (`.github/workflows/reusable-checks.yml`), and prints PASS or
FAIL for each:

| Check | Command | What to do if it fails |
| --- | --- | --- |
| Unit tests | `python -I -m unittest discover -s tools/tests` | only if you changed `tools/` |
| Register | `python -I tools/registry_report.py --check` | fix `registry/*.yaml` |
| Lifecycle | `python -I tools/lifecycle.py check` | see [lifecycle.md](lifecycle.md) |
| Dependencies | `python -I tools/deps_check.py` | fix the dependency in the register |
| Schemas and examples | `python -I tools/schema_check.py` | fix the schema or example |
| Publication eligibility | `python -I tools/publication_check.py` | remove material that is not eligible ([publication.md](publication.md)) |
| Licence metadata | `python -I tools/check_reuse.py --base upstream/main` | add the SPDX header ([licensing.md](licensing.md#5-machine-readable-representation-spdx--reuse)) |
| Text format | `python -I tools/check_format.py --base upstream/main` | LF line endings, no trailing whitespace |
| Generated views | `--check` of `dashboard.py`, `traceability.py`, `environment.py`, `contributors.py`; status pages from `registry_report.py` | regenerate instead of editing by hand, for example `python -I tools/environment.py` |

With `--workflows`, actionlint and zizmor also run on the workflow files
your change touches (committed changes); a missing linter is a FAIL. zizmor
1.33.1 reports a low `self-repository` finding in `ci.yml`,
`khronos-monitor.yml`, `milestones-deadlines.yml` and `weekly-report.yml`
on `main` as well: these four are known. A finding that `main` does not
have is yours to fix. With `--keep-going`, every
check runs even after a failure.

Generated views (`docs/status/`, `docs/extensions/`,
`docs/repositories.md` and others) are written from `registry/`. To change
one, change the register entry and regenerate. In PR #48, for example, the
contributor edited `registry/repositories.yaml` and regenerated
`docs/repositories.md` and the README register block with
`tools/environment.py`.

## 3 What local checks cannot show

- **The PR quality gate.** It checks your pull request description and
  whether a maintainer must confirm the change. It runs only on GitHub; see
  [external contributions](external-contributions.md#3-what-happens-after-you-open-the-pull-request).
- **A licence clearance.** A passing REUSE check is metadata only.
- **The restricted publication record.** Maintainers check that record before
  publishing; it is not public.
