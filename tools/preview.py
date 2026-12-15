#!/usr/bin/env python3
# SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
# SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
"""Static rendering of the repository as contributors browse it: local preview, or the public site build.

  python -I -m pip install -r tools/requirements-preview.txt
  python -I tools/preview.py --out DIR          # then open DIR/index.html in a browser
  python -I tools/preview.py --out DIR --check  # also report links that do not resolve
  python -I tools/preview.py --out DIR --portable  # self-contained copy that works from disk (file://)
  python -I tools/preview.py --out DIR --publish --commit SHA --check  # public site build (dashboard.yml)

Renders README.md (as index.html) and every Markdown page of the repository to HTML with GitHub-style heading
anchors, rewrites links between pages, copies site/ (the interactive dashboard) and the source files that pages
link to (YAML, JSON). External links are kept as they are. The output has no external resources.

--publish builds the public GitHub Pages site. The header states the deployment status and the commit. Links to
folders, and to files under dot-folders such as .github/ (which a static host does not serve), point to that commit
on GitHub instead of being copied.
"""
import argparse
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".mpeg-sd-preview"  # written into every output folder; only such folders are ever emptied
CSS = """body{font:15px/1.55 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#1f2328;margin:0}
main{max-width:1080px;margin:0 auto;padding:24px 32px 64px}
.banner{background:#fff8c5;border-bottom:1px solid #d4a72c;padding:8px 32px;font-size:13px}
.crumbs{font-size:13px;margin-bottom:12px} a{color:#0969da;text-decoration:none} a:hover{text-decoration:underline}
h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:.3em} h1{font-size:2em} h2{font-size:1.5em;margin-top:1.6em}
table{border-collapse:collapse;display:block;overflow:auto;margin:12px 0} th,td{border:1px solid #d1d9e0;padding:5px 10px;vertical-align:top}
th{background:#f6f8fa} tr:nth-child(2n) td{background:#fbfcfd}
code{background:#eff1f3;border-radius:4px;padding:.1em .35em;font-size:85%} pre{background:#f6f8fa;padding:14px;overflow:auto;border-radius:6px}
pre code{background:none;padding:0} blockquote{margin:0;padding:0 1em;color:#59636e;border-left:.25em solid #d1d9e0}
nav.top{background:#24292f;padding:0 32px;display:flex;flex-wrap:wrap;gap:2px}
nav.top a{color:#f6f8fa;padding:10px 10px;font-size:14px;display:inline-block}
nav.top a:hover,nav.top a.here{background:#3d444d;text-decoration:none}
nav.top a.feedback{background:#1f6feb;font-weight:600}nav.top a.feedback:hover,nav.top a.feedback.here{background:#388bfd}
.filter{margin:12px 0 0;padding:6px 10px;width:320px;max-width:100%;border:1px solid #d1d9e0;border-radius:6px;font:inherit}
"""
# Navigation for the contributor journeys (page path, label). Maintainer pages stay reachable from the landing page.
NAV = [("index.html", "Home"), ("docs/feedback.html", "Issues & feedback"), ("index.html#1-introduction", "Learn"),
       ("docs/extensions/index.html", "Extensions"), ("docs/implementations.html", "Implementations"),
       ("docs/gaps.html", "Missing deliverables"), ("docs/khronos-status.html", "Khronos"),
       ("docs/contributors.html", "Extension owners"),
       ("docs/contributor-workflow.html", "Contribute"), ("docs/part24.html", "Part 24"),
       ("docs/repositories.html", "Repositories"), ("site/index.html", "Dashboard")]
FEEDBACK_PAGE = "docs/feedback.html"  # highlighted in the navigation of every page


def nav_class(target, here):
    classes = (["feedback"] if target == FEEDBACK_PAGE else []) + (["here"] if target == here else [])
    return ' class="{}"'.format(" ".join(classes)) if classes else ""


# Adds a row filter above long tables. Served from the output folder (CSP script-src 'self').
PREVIEW_JS = """document.querySelectorAll("table").forEach(function (t) {
  var rows = Array.prototype.slice.call(t.querySelectorAll("tbody tr"));
  if (rows.length < 15) { return; }
  var box = document.createElement("input");
  box.type = "search"; box.className = "filter"; box.placeholder = "Filter these " + rows.length + " rows";
  box.setAttribute("aria-label", "Filter table rows");
  box.addEventListener("input", function () {
    var q = box.value.toLowerCase();
    rows.forEach(function (r) { r.style.display = r.textContent.toLowerCase().indexOf(q) < 0 ? "none" : ""; });
  });
  t.parentNode.insertBefore(box, t);
});
"""
VIEWING = """MPEG-I Scene Description contributor environment: local preview
=================================================================

This folder is a static copy of the proposed MPEGGroup/Scene-Description pages. It is not published and has not
been approved by WG 3. It needs no web server, no account and no network access, except for links to external
sites (ISO, Khronos, GitHub, MPEG GitLab; MPEG GitLab requires an MPEG account).

To view: open index.html in a web browser (double-click it, or drag it into a browser window).

Main pages:
  index.html                          landing page
  docs/extensions/index.html          extension catalogue
  docs/implementations.html           implementations, tools and demonstrations
  docs/gaps.html                      missing deliverables
  docs/khronos-status.html            Khronos registration and discussions
  docs/contributor-workflow.html      how to contribute
  site/index.html                     interactive dashboard
"""

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self'">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{css}</style></head>
<body><nav class="top">{nav}</nav><div class="banner">{banner}</div>
<main><div class="crumbs"><a href="{home}">MPEGGroup/Scene-Description</a> / {path}</div>
{body}
</main><script src="{up}assets/preview.js"></script></body></html>
"""
LOCAL_BANNER = ("Local preview of the MPEGGroup/Scene-Description contributor environment (branch {branch}). "
                "Not published.")
PUBLIC_BANNER = ("Public entry point for ISO/IEC 23090-14 and 23090-24, deployed following the agreement of the MPEG-I "
                 "Scene Description ad hoc group of 14 December 2026. The procedures described here are proposals to "
                 "WG 3 and are not yet adopted; the MPEG output documents and the ISO/IEC text remain authoritative. "
                 'Built from <a href="{repo}/commit/{commit}">{short}</a>.')
REPO_URL = "https://github.com/MPEGGroup/Scene-Description"


def slugify(value, separator="-"):
    """GitHub-style anchor: lower case, drop punctuation except hyphens and spaces, spaces to hyphens."""
    v = re.sub(r"<[^>]+>", "", value).strip().lower()
    v = re.sub(r"[^\w\- ]", "", v, flags=re.UNICODE)
    return v.replace(" ", separator)


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def target_html(rel_md):
    p = Path(rel_md)
    return str(p.with_name("index.html") if p.name == "README.md" and str(p) != "README.md" else
               (Path("index.html") if str(p) == "README.md" else p.with_suffix(".html"))).replace("\\", "/")


def rewrite_links(body, src_rel, pages, copied, missing, anchors=None, github=None):
    """github: 'https://github.com/<owner>/<repo>/{kind}/<commit>/' template for --publish, else None."""
    src_dir = Path(src_rel).parent

    def fix(m):
        attr, url = m.group(1), html.unescape(m.group(2))
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]+:", url) or url.startswith("#"):
            return m.group(0)  # scheme (two or more letters; a single letter is a drive, handled below) or anchor
        path, _, frag = url.partition("#")
        if path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", path):
            missing.append((src_rel, url))  # absolute paths do not resolve on GitHub
            return m.group(0)
        parts = []
        for part in re.split(r"[/\\]", (src_dir / path).as_posix() if path else src_rel):
            if part == "..":
                if not parts:
                    missing.append((src_rel, url))  # points above the repository root
                    return m.group(0)
                parts.pop()
            elif part not in (".", ""):
                parts.append(part)
        tgt = "/".join(parts)
        if path.endswith("/") or (ROOT / tgt).is_dir():
            if f"{tgt}/README.md".lstrip("/") in pages:
                tgt = f"{tgt}/README.md".lstrip("/")
            elif github and (ROOT / tgt).is_dir():
                return f'{attr}="{html.escape(github.format(kind="tree") + tgt + ("#" + frag if frag else ""))}"'
            else:
                return m.group(0)
        if github and tgt not in pages and (ROOT / tgt).is_file() and any(x.startswith(".") for x in tgt.split("/")):
            return f'{attr}="{html.escape(github.format(kind="blob") + tgt + ("#" + frag if frag else ""))}"'
        if tgt in pages:
            new = target_html(tgt)
            if frag and anchors is not None:
                anchors.append((src_rel, url, new, frag))
        elif (ROOT / tgt).is_file():
            copied.add(tgt)
            new = tgt
        else:
            missing.append((src_rel, url))
            return m.group(0)
        up = "../" * len(Path(target_html(src_rel)).parent.parts)
        return f'{attr}="{html.escape(up + new + ("#" + frag if frag else ""))}"'

    return re.sub(r'(href|src)="([^"]+)"', fix, body)


def unsafe_out(out):
    """Reason why OUT must not be used as the output folder, or None."""
    if out == ROOT or ROOT in out.parents:
        return "--out must be outside the repository"
    if out in ROOT.parents:
        return "--out must not contain the repository"
    if out == Path.home() or out in Path.home().parents or out.parent == out:
        return "--out must not be the home folder, one of its parents or a drive root"
    if out.exists() and (not out.is_dir() or (any(out.iterdir()) and not (out / MARKER).is_file())):
        return f"--out exists and was not created by this tool (no {MARKER} file); choose a new or empty folder"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--branch", default="local")
    ap.add_argument("--check", action="store_true", help="exit 1 if a relative link does not resolve")
    ap.add_argument("--portable", action="store_true",
                    help="embed the dashboard data and write VIEWING.txt, so the copy works when opened from disk")
    ap.add_argument("--publish", action="store_true",
                    help="public site build: deployment header, folder and dot-folder links to GitHub at --commit")
    ap.add_argument("--commit", help="full commit id the site is built from (required with --publish)")
    ap.add_argument("--repo-url", default=REPO_URL)
    a = ap.parse_args(argv)
    if a.publish and (a.portable or not a.commit or not re.fullmatch(r"[0-9a-f]{40}", a.commit)):
        print("ERROR --publish needs --commit with a full 40-character commit id and cannot be combined with --portable")
        return 2
    github = f"{a.repo_url}/{{kind}}/{a.commit}/" if a.publish else None
    banner = (PUBLIC_BANNER.format(repo=html.escape(a.repo_url), commit=a.commit, short=a.commit[:7]) if a.publish
              else LOCAL_BANNER.format(branch=html.escape(a.branch)))
    try:
        import markdown
    except ImportError:
        print("ERROR install the preview dependency: python -I -m pip install -r tools/requirements-preview.txt")
        return 2
    out = a.out.resolve()
    reason = unsafe_out(out)
    if reason:
        print(f"ERROR {reason}")
        return 2
    pages = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in ROOT.rglob("*.md")
                   if ".git" not in p.parts and "restricted" not in p.parts
                   and not (a.publish and any(x.startswith(".") for x in p.relative_to(ROOT).parts)))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).write_text("Output of tools/preview.py; this folder is replaced on the next run.\n", encoding="utf-8")
    copied, missing, anchors, ids = set(), [], [], {}
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                           extension_configs={"toc": {"slugify": slugify}})
    for rel in pages:
        text = strip_comments((ROOT / rel).read_text(encoding="utf-8"))
        md.reset()
        body = md.convert(text)
        for m2 in re.finditer(r'href="#([^"]+)"', body):
            anchors.append((rel, '#' + m2.group(1), target_html(rel), html.unescape(m2.group(1))))
        body = rewrite_links(body, rel, set(pages), copied, missing, anchors, github)
        ids[target_html(rel)] = set(re.findall(r'id="([^"]+)"', body))
        m = re.search(r"<h1[^>]*>(.*?)</h1>", body)
        title = re.sub(r"<[^>]+>", "", m.group(1)) if m else rel
        dest = out / target_html(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        up = "../" * len(Path(target_html(rel)).parent.parts)
        home = up + "index.html"
        here = target_html(rel)
        nav = "".join('<a href="{}{}"{}>{}</a>'.format(up, t, nav_class(t, here), html.escape(lbl)) for t, lbl in NAV)
        dest.write_text(PAGE.format(title=html.escape(title), css=CSS, banner=banner, home=home,
                                    path=html.escape(rel), body=body, nav=nav, up=up), encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "site", out / "site")
    (out / "assets").mkdir(exist_ok=True)
    (out / "assets/preview.js").write_text(PREVIEW_JS, encoding="utf-8", newline="\n")
    if a.portable:
        data = (ROOT / "site/dashboard.json").read_text(encoding="utf-8")
        (out / "site/dashboard-data.js").write_text("window.MPEG_SD_DASHBOARD = " + data.strip() + ";\n",
                                                    encoding="utf-8", newline="\n")
        idx = out / "site/index.html"
        page = idx.read_text(encoding="utf-8")
        tag = '<script src="dashboard.js"></script>'
        if tag not in page:
            print("ERROR site/index.html has no dashboard.js script tag; cannot embed the data")
            return 2
        idx.write_text(page.replace(tag, '<script src="dashboard-data.js"></script>\n' + tag), encoding="utf-8", newline="\n")
        (out / "VIEWING.txt").write_text(VIEWING, encoding="utf-8", newline="\n")
    if a.publish:
        # The dashboard has its own strict CSP (no inline styles): the notice is styled from dashboard.css.
        idx = out / "site/index.html"
        page = idx.read_text(encoding="utf-8")
        if "<body>" not in page:
            print("ERROR site/index.html has no <body> tag; cannot add the site notice")
            return 2
        notice = ('<div class="site-notice" role="note">' + banner +
                  ' <a href="../index.html">Back to the public entry point</a></div>')
        idx.write_text(page.replace("<body>", "<body>\n" + notice, 1), encoding="utf-8", newline="\n")
        with (out / "site/dashboard.css").open("a", encoding="utf-8", newline="\n") as css:
            css.write("\n/* Public site notice (added by tools/preview.py --publish) */\n"
                      ".site-notice{background:#fff8c5;border-bottom:1px solid #d4a72c;padding:8px 16px;"
                      "font-size:13px;color:#24292f}\n.site-notice a{color:#0969da}\n")
    for rel in sorted(copied):
        if rel.startswith("site/"):
            continue
        d = out / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, d)
    print(f"preview: {len(pages)} page(s), {len(copied)} linked file(s) copied, site/ copied -> {out / 'index.html'}")
    for src, url, page, frag in anchors:
        if frag not in ids.get(page, set()):
            missing.append((src, url))
    upstream = [(s, u) for s, u in missing if s.startswith('MPEG_')]
    own = [(s, u) for s, u in missing if not s.startswith('MPEG_')]
    for src, url in upstream:
        print(f"warning unresolved link in upstream package {src}: {url} (pre-existing; packages are not edited here)")
    for src, url in own:
        print(f"{'ERROR' if a.check else 'warning'} unresolved link or anchor in {src}: {url}")
    print(f"links: {len(own)} unresolved in repository pages, {len(upstream)} pre-existing in upstream packages")
    return 1 if (a.check and own) else 0


if __name__ == "__main__":
    sys.exit(main())
