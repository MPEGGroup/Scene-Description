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

Presentation is kept apart from content: the page layout, the shared components (header, navigation, notice,
footer), the landing portal, the stylesheet, the table script and the MPEG logo live in theme/ (theme/README.md).
This tool only assembles them; it never changes the text of a page.
"""
import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "theme"
MARKER = ".mpeg-sd-preview"  # written into every output folder; only such folders are ever emptied
SITE_NAME = "MPEG-I Scene Description"


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def renderer():
    """Python-Markdown as the site uses it, with headings as GitHub renders them (CommonMark ATX headings).

    Python-Markdown makes any line that starts with '#' a heading, also without a space after the '#'. A list item
    or line such as '- #2573 also edits ...' (a pull request or issue reference) then becomes a large heading on
    the site, while GitHub shows it as text. Here a heading needs a space, a tab or the end of the line after its
    1 to 6 '#' characters; everything else is Python-Markdown's own heading processor, unchanged.
    """
    import markdown
    from markdown.blockprocessors import HashHeaderProcessor
    from markdown.extensions import Extension
    level = "(?P<level>#{1,6})"
    if level not in HashHeaderProcessor.RE.pattern:
        raise RuntimeError("unsupported Markdown version: the heading pattern has no " + level)

    class AtxHeading(HashHeaderProcessor):
        RE = re.compile(HashHeaderProcessor.RE.pattern.replace(level, level + r"(?=[ \t]|\n|$)", 1))

    class GitHubHeadings(Extension):
        def extendMarkdown(self, md):
            md.parser.blockprocessors.register(AtxHeading(md.parser), "hashheader", 70)  # replaces the default

    return markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists", GitHubHeadings()],
                             extension_configs={"toc": {"slugify": slugify}})


def theme_text(name):
    return (THEME / name).read_text(encoding="utf-8")


def components(text):
    """'== name ==' sections of theme/components.html, comments removed."""
    parts = re.split(r"^== ([a-z]+) ==\n", strip_comments(text), flags=re.M)
    return {parts[i]: parts[i + 1].strip("\n") for i in range(1, len(parts) - 1, 2)}


CSS = theme_text("site.css")          # shared stylesheet, written to assets/site.css
PREVIEW_JS = theme_text("site.js")    # table filter, written to assets/preview.js
COMPONENTS = components(theme_text("components.html"))
THEME_ASSETS = {"site.css": "site.css", "mpeg-logo.png": "mpeg-logo.png",
                "mpeg-logo-inverted.png": "mpeg-logo-inverted.png", "site.js": "preview.js"}  # theme/ -> assets/
# Navigation for the contributor journeys (page path, label). Maintainer pages stay reachable from the landing page.
NAV = [("index.html", "Home"), ("docs/feedback.html", "Issues & feedback"), ("index.html#1-introduction", "Learn"),
       ("docs/extensions/index.html", "Extensions"), ("docs/implementations.html", "Implementations"),
       ("docs/gaps.html", "Missing deliverables"), ("docs/khronos-status.html", "Khronos"),
       ("docs/contributors.html", "Extension owners"),
       ("docs/contributor-workflow.html", "Contribute"), ("docs/part24.html", "Part 24"),
       ("docs/repositories.html", "Repositories"), ("site/index.html", "Dashboard")]
FEEDBACK_PAGE = "docs/feedback.html"  # highlighted in the navigation of every page
QUICK_LINKS = (FEEDBACK_PAGE, "docs/extensions/index.html")  # stay visible beside the collapsed mobile menu


def nav_class(target, here):
    classes = (["feedback"] if target == FEEDBACK_PAGE else []) + (["here"] if target == here else [])
    return ' class="{}"'.format(" ".join(classes)) if classes else ""


def nav_links(up, here):
    return "".join('<a href="{}{}"{}{}{}>{}</a>'.format(up, t, " data-quick" if t in QUICK_LINKS else "",
                                                       ' aria-current="page"' if t == here else "",
                                                       nav_class(t, here), html.escape(lbl)) for t, lbl in NAV)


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

PAGE = strip_comments(theme_text("layout.html")).lstrip("\n")
# Presentation of the controlled status vocabulary in table columns headed "Status" or "State": the text stays as it
# is; a class adds colour (theme/README.md). Only exact values are decorated; anything else is left unchanged.
STATUS_CLASSES = {
    "verified": "ok", "migrated": "ok", "resolved": "ok", "published": "ok",
    "migrated-with-change": "info", "staged-new": "info", "submitted": "info", "historical-record": "info",
    "claimed, not verified": "pending", "in review": "pending", "under review": "pending",
    "under discussion": "pending", "pending-n1896": "pending", "pending with khronos": "pending",
    "decision-needed": "pending", "in-development": "pending", "not-started": "pending", "todo": "pending",
    "not found": "gap",
    "dropped-with-reason": "muted", "withheld-restricted": "muted",
}
EXTENSIONS_PAGE = "docs/extensions/index.html"


def plain(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def decorate_tables(body):
    """Wrap each table in a keyboard-scrollable region named after the preceding heading; mark status values."""
    out, pos, heading = [], 0, "Table"
    for m in re.finditer(r"<h[1-6][^>]*>(.*?)</h[1-6]>|<table>.*?</table>", body, flags=re.S):
        if m.group(0).startswith("<h"):
            heading = plain(m.group(1)) or heading
            continue
        table = m.group(0)
        head = re.search(r"<thead>(.*?)</thead>", table, flags=re.S)
        cols = [i for i, th in enumerate(re.findall(r"<th[^>]*>(.*?)</th>", head.group(1), flags=re.S))
                if plain(th).lower() in ("status", "state")] if head else []

        def row(rm):
            n = -1

            def cell(cm):
                nonlocal n
                n += 1
                cls = STATUS_CLASSES.get(plain(cm.group(2)).lower()) if n in cols and "<" not in cm.group(2) else None
                if not cls:
                    return cm.group(0)
                return f'<td{cm.group(1)}><span class="pill pill-{cls}">{cm.group(2).strip()}</span></td>'
            return re.sub(r"<td([^>]*)>(.*?)</td>", cell, rm.group(0), flags=re.S)
        if cols:
            table = re.sub(r"<tr>.*?</tr>", row, table, flags=re.S)
        out.append(body[pos:m.start()])
        out.append('<div class="table-scroll" role="region" tabindex="0" aria-label="{}">{}</div>'.format(
            html.escape(heading + " (table)"), table))
        pos = m.end()
    out.append(body[pos:])
    return "".join(out)


def crumbs(rel, title, up):
    """Breadcrumb trail: Home, the section (extension pages), the page."""
    here = target_html(rel)
    if here == "index.html":
        return ""
    items = [f'<a href="{up}index.html">Home</a>']
    if (rel.startswith("docs/extensions/") and here != EXTENSIONS_PAGE) or rel.startswith("MPEG_"):
        items.append(f'<a href="{up}{EXTENSIONS_PAGE}">Extensions</a>')  # extension pages and packages
    items.append(f'<span aria-current="page">{html.escape(title)}</span>')
    return ('<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(f"<li>{i}</li>" for i in items) +
            "</ol></nav>\n")


def glance(data):
    """Counts by lifecycle stage from site/dashboard.json (same data as the dashboard); informational only."""
    entries = data.get("entries", [])
    items = [f"<li><strong>{len(entries)}</strong><span>register entries</span></li>"]
    for s in data.get("stages", []):
        n = sum(1 for e in entries if e.get("stage") == s.get("id"))
        if n:
            items.append(f"<li><strong>{n}</strong><span>{html.escape(s.get('title', s.get('id', '')))}</span></li>")
    return ('<section class="glance" aria-labelledby="register-at-a-glance">'
            '<h2 id="register-at-a-glance">The register at a glance</h2><ul>' + "".join(items) + "</ul>"
            f"<p>Entries by lifecycle stage in the public register (generated {html.escape(str(data.get('generated', '')))}). "
            "A stage is informational: it does not make an extension eligible for publication or for Khronos "
            'submission. <a href="site/index.html">Open the dashboard</a> &#183; '
            '<a href="docs/lifecycle.md">How the lifecycle works</a></p></section>')


def chrome(up, here, banner, summary, repo_url):
    """Header, main navigation and deployment notice of a page (theme/components.html)."""
    return (COMPONENTS["header"].format(up=up, nav=nav_links(up, here), repo=html.escape(repo_url)) + "\n" +
            COMPONENTS["banner"].format(banner=banner, summary=summary))


def home_portal():
    fragment = strip_comments(theme_text("home.html")).strip("\n")
    data = json.loads((ROOT / "site/dashboard.json").read_text(encoding="utf-8"))
    return fragment.replace('<div data-slot="glance"></div>', glance(data))


# One-line summaries of the notice; the full text above stays available in the expandable detail.
PUBLIC_SUMMARY = ('<strong>Public entry point</strong><span class="notice-long"> (agreed by the ad hoc group, '
                  '14 December 2026)</span> <span class="sep">&#183;</span> WG 3 procedures: '
                  '<strong>proposed</strong> <span class="sep">&#183;</span> Normative: <strong>the ISO/IEC text '
                  'is authoritative</strong> <span class="notice-more">Details</span>')
LOCAL_SUMMARY = ('<strong>Local preview</strong> <span class="sep">&#183;</span> not published '
                 '<span class="notice-more">Details</span>')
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
    summary = PUBLIC_SUMMARY if a.publish else LOCAL_SUMMARY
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
    md = renderer()
    for rel in pages:
        text = strip_comments((ROOT / rel).read_text(encoding="utf-8"))
        md.reset()
        body = md.convert(text)
        for m2 in re.finditer(r'href="#([^"]+)"', body):
            anchors.append((rel, '#' + m2.group(1), target_html(rel), html.unescape(m2.group(1))))
        m = re.search(r"<h1[^>]*>(.*?)</h1>", body)
        title = plain(m.group(1)) if m else rel
        here = target_html(rel)
        if here == "index.html":
            # Landing portal above the complete README; the portal's h1 carries the README title and its anchor.
            body = (home_portal() + '\n<div class="reference"><p class="reference-label">Overview and reference</p>\n' +
                    body.replace(m.group(0), "", 1) + "\n</div>") if m else body
        body = rewrite_links(body, rel, set(pages), copied, missing, anchors, github)
        body = decorate_tables(body)
        ids[here] = set(re.findall(r'id="([^"]+)"', body))
        dest = out / here
        dest.parent.mkdir(parents=True, exist_ok=True)
        up = "../" * len(Path(here).parent.parts)
        source = ('<p class="page-source">Generated from <a href="{}">{}</a> in the repository.</p>'.format(
            html.escape(f"{a.repo_url}/blob/{a.commit if a.publish else 'main'}/{quote(rel)}"), html.escape(rel)))
        dest.write_text(PAGE.format(
            title=html.escape(title if title == SITE_NAME else f"{title} · {SITE_NAME}"),
            body_class="home" if here == "index.html" else "page", up=up, body=body, source=source,
            header=chrome(up, here, banner, summary, a.repo_url), crumbs=crumbs(rel, title, up),
            footer=COMPONENTS["footer"].format(up=up, repo=html.escape(a.repo_url))),
            encoding="utf-8", newline="\n")
    shutil.copytree(ROOT / "site", out / "site")
    (out / "assets").mkdir(exist_ok=True)
    for src, dst in THEME_ASSETS.items():
        shutil.copyfile(THEME / src, out / "assets" / dst)
    # The dashboard is generated by tools/dashboard.py; it receives the same header, navigation and footer here.
    # Its own strict CSP (no inline styles) allows the shared stylesheet and the logo (same origin).
    idx = out / "site/index.html"
    page = idx.read_text(encoding="utf-8")
    link = '<link rel="stylesheet" href="dashboard.css">'
    if "<body>" not in page or "</body>" not in page or link not in page:
        print("ERROR site/index.html lacks <body>, </body> or the dashboard.css link; cannot apply the site layout")
        return 2
    page = page.replace(link, link + '\n<link rel="stylesheet" href="../assets/site.css">', 1)
    # Public build: the deployment notice follows the navigation (styled from dashboard.css, see below).
    notice = ('\n<div class="site-notice" role="note"><details class="notice"><summary>' + summary + '</summary>\n<p>' +
              banner + ' <a href="../index.html">Back to the public entry point</a></p></details></div>') if a.publish else ""
    page = page.replace("<body>", '<body class="dashboard">\n' + COMPONENTS["header"].format(
        up="../", nav=nav_links("../", "site/index.html"), repo=html.escape(a.repo_url)) + notice, 1)
    page = page.replace("</body>", COMPONENTS["footer"].format(up="../", repo=html.escape(a.repo_url)) +
                        '\n<script src="../assets/preview.js"></script>\n</body>', 1)  # mobile menu (same origin)
    idx.write_text(page, encoding="utf-8", newline="\n")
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
