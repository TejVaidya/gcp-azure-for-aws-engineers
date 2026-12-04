#!/usr/bin/env python3
"""Build the static site from ../docs into ../_site.

    pip install -r web/requirements.txt
    python web/build.py            # output in _site/
"""
import html
import json
import os
import re
import shutil
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
WEB = ROOT / "web"
OUT = ROOT / "_site"
REPO = os.environ.get("GITHUB_REPOSITORY", "TejVaidya/gcp-azure-for-aws-engineers")
REPO_URL = f"https://github.com/{REPO}"

SITE_TITLE = "AWS to GCP and Azure"
FEATURED = ["S3", "EC2", "Secrets Manager", "API Gateway", "RDS (Postgres/MySQL/SQL Server)", "Athena", "Data Firehose"]
TITLE_OVERRIDES = {"00-index": "About this guide"}


# ---------------------------------------------------------------- markdown
def fix_lists(text: str) -> str:
    """python-markdown needs a blank line before a list; the docs don't always have one."""
    out, fence, prev = [], False, ""
    item = re.compile(r"^\s*([-*]|\d+\.)\s")
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence and item.match(line) and prev.strip() and not item.match(prev) and not prev.startswith((" ", "\t", "|")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def render(md_text: str):
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists", "codehilite"],
        extension_configs={
            "codehilite": {"css_class": "hl", "guess_lang": False, "noclasses": False},
            "toc": {"toc_depth": "2-3"},
        },
    )
    body = md.convert(fix_lists(md_text))
    return body, md.toc_tokens


def flatten(tokens):
    for t in tokens:
        yield t
        yield from flatten(t.get("children", []))


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


# ---------------------------------------------------------------- load docs
class Doc:
    def __init__(self, path: Path):
        self.stem = path.stem
        self.raw = path.read_text(encoding="utf-8")
        m = re.search(r"^# (.+)$", self.raw, re.M)
        title = m.group(1).strip() if m else self.stem
        title = re.sub(r"^\d+\.\s*", "", title)
        self.title = TITLE_OVERRIDES.get(self.stem, title)
        self.slug = "about" if self.stem == "00-index" else re.sub(r"^\d+-", "", self.stem)
        self.url = f"{self.slug}.html"


docs = [Doc(p) for p in sorted(DOCS.glob("*.md"))]
by_stem = {d.stem + ".md": d for d in docs}


def link_filenames(body: str) -> str:
    def sub(m):
        d = by_stem.get(m.group(1))
        return f'<a href="{d.url}"><code>{m.group(1)}</code></a>' if d else m.group(0)
    return re.sub(r"<code>(\d\d-[a-z0-9\-]+\.md)</code>", sub, body)


def cloud_headers(body: str) -> str:
    for cls, word in (("aws", "AWS"), ("gcp", "GCP"), ("azure", "Azure")):
        body = re.sub(rf"<th>({word}\b)", rf'<th class="th-{cls}">\1', body)
    body = re.sub(r"<table>", '<div class="table-wrap"><table>', body)
    return body.replace("</table>", "</table></div>")


# ---------------------------------------------------------------- data for translator + plan
def parse_mapping():
    text = (DOCS / "01-service-mapping.md").read_text(encoding="utf-8")
    rows, cat = [], ""
    for line in text.splitlines():
        if line.startswith("## "):
            cat = line[3:].strip()
        elif line.startswith("|") and not re.match(r"^\|[\s\-|]+\|?$", line):
            cells = [re.sub(r"[*`]", "", c).strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 3 or cells[0].lower() == "aws":
                continue
            aws = "" if "n/a in AWS" in cells[0] else cells[0]
            name = cells[0].replace(" (n/a in AWS)", "")
            rows.append({"aws": aws or "None", "gcp": cells[1] or "None", "azure": cells[2] or "None",
                         "note": cells[3] if len(cells) > 3 else "", "cat": cat,
                         "name": name, "featured": cells[0] in FEATURED})
    return rows


def parse_plan():
    text = (DOCS / "10-study-plan-and-labs.md").read_text(encoding="utf-8")
    weeks, cur = [], None
    for line in text.splitlines():
        m = re.match(r"^## (Week (\d+)(?: and onward)?: (.+))$", line)
        if m:
            cur = {"n": int(m.group(2)), "title": m.group(3), "anchor": slugify(m.group(1), "-"), "labs": []}
            weeks.append(cur)
        elif line.startswith("## "):
            cur = None
        elif cur:
            lm = re.match(r"^- (Lab \d[A-Z])\b", line)
            if lm:
                cur["labs"].append(lm.group(1))
    return weeks


def parse_index_descriptions():
    out = {}
    for line in (DOCS / "00-index.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d\d-[a-z0-9\-]+\.md)\s*\|\s*(.+?)\s*\|\s*$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


# ---------------------------------------------------------------- html shell
THEME_INIT = (
    "<script>(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}"
    "if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
    "document.documentElement.dataset.theme=t})()</script>"
)


def esc(s):
    return html.escape(s, quote=True)


def nav_html(current: str) -> str:
    items = [f'<a href="index.html"{" aria-current=\"page\"" if current == "index" else ""}>Translator</a>']
    for d in docs:
        cur = ' aria-current="page"' if d.slug == current else ""
        items.append(f'<a href="{d.url}"{cur}>{esc(d.title)}</a>')
    return "\n".join(items)


def page(*, slug, title, main, toc_html="", home=False, description=""):
    toc_block = f'<aside class="toc" aria-label="On this page">{toc_html}</aside>' if toc_html else ""
    cls = "home" if home else ("has-toc" if toc_html else "")
    full_title = SITE_TITLE if home else f"{title} | {SITE_TITLE}"
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description or 'Service equivalents, deployment recipes and a lab plan for AWS engineers learning GCP and Azure.')}">
{THEME_INIT}
<link rel="preload" href="assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <button class="icon-btn" id="menu-btn" aria-label="Open navigation" aria-expanded="false" aria-controls="sidebar">
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M3 5h14M3 10h14M3 15h14"/></svg>
  </button>
  <a class="brand" href="index.html"><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>{SITE_TITLE}</a>
  <button class="icon-btn" id="search-btn-top" aria-label="Search"><svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="9" cy="9" r="5.5"/><path d="m13.5 13.5 3.5 3.5"/></svg></button>
</header>
<div class="shell">
  <nav class="sidebar" id="sidebar" aria-label="Guide">
    <a class="brand" href="index.html"><span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>{SITE_TITLE}</a>
    <button class="search-btn" id="search-btn">Search the guide <kbd>Ctrl K</kbd></button>
    <div class="nav-links">
{nav_html(slug)}
    </div>
    <div class="side-foot">
      <div class="progress-mini" id="progress-mini" hidden></div>
      <div class="side-actions">
        <button class="text-btn" id="theme-btn" aria-label="Toggle color theme">Theme</button>
        <a class="text-btn" href="{REPO_URL}">Source on GitHub</a>
      </div>
    </div>
  </nav>
  <main id="main" tabindex="-1">
{main}
  </main>
  {toc_block}
</div>
<div class="scrim" id="scrim" hidden></div>
<dialog id="search-dialog" aria-label="Search">
  <form method="dialog" class="sd-form">
    <input id="search-input" type="search" placeholder="Search all docs: Event Hubs, signed URL, KEDA" autocomplete="off" aria-label="Search the guide">
  </form>
  <ul id="search-results" role="listbox"></ul>
  <p class="sd-hint">Arrow keys to move, Enter to open, Esc to close</p>
</dialog>
<script src="assets/app.js" defer></script>
</body>
</html>
"""


def toc_markup(tokens) -> str:
    items = []
    for t in tokens:
        if t["level"] == 1:
            tokens_children = t.get("children", [])
            return toc_markup(tokens_children)
        sub = ""
        if t.get("children"):
            sub = "<ul>" + "".join(f'<li><a href="#{c["id"]}">{esc(strip_tags(c["name"]))}</a></li>' for c in t["children"]) + "</ul>"
        items.append(f'<li><a href="#{t["id"]}">{esc(strip_tags(t["name"]))}</a>{sub}</li>')
    return "<p class=\"toc-title\">On this page</p><ul>" + "".join(items) + "</ul>" if items else ""


def build_doc_page(i: int, d: Doc, search_index: list):
    body, tokens = render(d.raw)
    # drop the first h1 from the body; we render our own heading
    body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
    body = cloud_headers(link_filenames(body))
    for t in flatten(tokens):
        pass
    toc_html = toc_markup(tokens)

    # search index (by h2/h3 sections)
    parts = re.split(r'(?=<h[23] id=")', body)
    intro = strip_tags(parts[0])
    if intro:
        search_index.append({"d": d.title, "u": d.url, "h": d.title, "t": intro[:600]})
    for p in parts[1:]:
        m = re.match(r'<h[23] id="([^"]+)">(.*?)</h[23]>', p, re.S)
        if m:
            search_index.append({"d": d.title, "u": f"{d.url}#{m.group(1)}", "h": strip_tags(m.group(2)),
                                 "t": strip_tags(p[m.end():])[:600]})

    prev_l = f'<a class="pn prev" href="{docs[i-1].url}"><span>Previous</span>{esc(docs[i-1].title)}</a>' if i > 0 else "<span></span>"
    next_l = f'<a class="pn next" href="{docs[i+1].url}"><span>Next</span>{esc(docs[i+1].title)}</a>' if i < len(docs) - 1 else "<span></span>"
    edit = f'<a class="edit" href="{REPO_URL}/edit/main/docs/{d.stem}.md">Edit this page on GitHub</a>'
    main = f'<article class="prose"><h1>{esc(d.title)}</h1>\n{body}\n<div class="pn-row">{prev_l}{next_l}</div>\n<p class="edit-row">{edit}</p></article>'
    (OUT / d.url).write_text(page(slug=d.slug, title=d.title, main=main, toc_html=toc_html), encoding="utf-8")


def row_html(r) -> str:
    note = f'<p class="note">{esc(r["note"])}</p>' if r["note"] else ""
    return (
        '<div class="row" role="listitem">'
        f'<div class="cell aws"><span class="cl">AWS</span>{esc(r["aws"])}</div>'
        f'<div class="cell gcp"><span class="cl">GCP</span>{esc(r["gcp"])}</div>'
        f'<div class="cell azure"><span class="cl">Azure</span>{esc(r["azure"])}</div>'
        f"{note}</div>"
    )


def build_home(mapping, weeks, descs):
    featured = [next(r for r in mapping if r["name"] == n or r["aws"] == n) for n in FEATURED]
    rows = "\n".join(row_html(r) for r in featured)
    plan = "\n".join(
        f'<li data-week="{w["n"]}" data-labs="{esc(",".join(w["labs"]))}"><a href="study-plan-and-labs.html#{w["anchor"]}">'
        f'<span class="wk">Week {w["n"]}</span><span class="wt">{esc(w["title"])}</span>'
        f'<span class="wp" data-total="{len(w["labs"])}">{("0 of %d labs" % len(w["labs"])) if w["labs"] else "Your project"}</span></a></li>'
        for w in weeks
    )
    ref = "\n".join(
        f'<li><a href="{d.url}"><strong>{esc(d.title)}</strong><span>{esc(descs.get(d.stem + ".md", ""))}</span></a></li>'
        for d in docs if d.stem != "00-index"
    )
    main = f"""<section class="hero">
  <h1>Your AWS knowledge, translated to GCP and Azure</h1>
  <p class="lede">Look up any service you already know, follow a seven-week lab plan, then deploy a Django app on both clouds.</p>
</section>
<section class="translator" aria-labelledby="tr-h">
  <h2 id="tr-h" class="sr">Service translator</h2>
  <label class="sr" for="q">Search services</label>
  <input id="q" type="search" placeholder="Search {len(mapping)} services, e.g. Athena" autocomplete="off" spellcheck="false">
  <div class="tr-head" aria-hidden="true"><span class="aws">AWS</span><span class="gcp">GCP</span><span class="azure">Azure</span></div>
  <div id="tr-rows" role="list">
{rows}
  </div>
  <p id="tr-meta" class="meta" aria-live="polite">The seven services you already use. Type to search the full table.</p>
</section>
<script type="application/json" id="mapping-data">{json.dumps(mapping, separators=(",", ":"))}</script>
<section class="block">
  <h2>Seven weeks, one real project at the end</h2>
  <p class="blurb">Each week has labs you can tick off. Progress is saved in this browser.</p>
  <ol class="weeks" id="weeks">
{plan}
  </ol>
</section>
<section class="block">
  <h2>Reference</h2>
  <ul class="ref">
{ref}
  </ul>
</section>
<section class="block mcp">
  <h2>Use it from Claude</h2>
  <p>The same docs ship with a small MCP server (<code>list_docs</code>, <code>read_doc</code>, <code>search_docs</code>, <code>lookup_service</code>). Clone the repo, run <code>pip install -r requirements.txt</code>, then add <code>python server.py</code> to your MCP client. <a href="{REPO_URL}#mcp-server">Setup steps</a>.</p>
</section>"""
    (OUT / "index.html").write_text(
        page(slug="index", title=SITE_TITLE, main=main, home=True,
             description="Look up the GCP and Azure equivalent of any AWS service, follow a seven-week lab plan, and deploy a Django app on both."),
        encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets" / "fonts").mkdir(parents=True)
    for f in (WEB / "fonts").glob("*.woff2"):
        shutil.copy(f, OUT / "assets" / "fonts" / f.name)
    for name in ("app.js", "favicon.svg"):
        shutil.copy(WEB / name, OUT / "assets" / name)

    light = HtmlFormatter(style="friendly").get_style_defs(".hl")
    dark = HtmlFormatter(style="github-dark").get_style_defs('[data-theme="dark"] .hl')
    light = re.sub(r"\.hl \{[^}]*background[^}]*\}", "", light)
    dark = re.sub(r"\[data-theme=\"dark\"\] \.hl \{[^}]*\}", "", dark)
    css = (WEB / "style.css").read_text(encoding="utf-8")
    (OUT / "assets" / "style.css").write_text(css + "\n/* syntax */\n" + light + "\n" + dark + "\n", encoding="utf-8")

    (OUT / ".nojekyll").write_text("")
    search_index: list = []
    for i, d in enumerate(docs):
        build_doc_page(i, d, search_index)
    build_home(parse_mapping(), parse_plan(), parse_index_descriptions())
    (OUT / "assets" / "search.json").write_text(json.dumps(search_index, separators=(",", ":")), encoding="utf-8")
    (OUT / "404.html").write_text(page(
        slug="404", title="Page not found",
        main='<article class="prose"><h1>Page not found</h1><p>That page does not exist. Go back to the <a href="index.html">translator</a> or pick a doc from the sidebar.</p></article>'),
        encoding="utf-8")
    print(f"built {len(docs)} docs, {len(search_index)} search entries -> {OUT}")


if __name__ == "__main__":
    main()
