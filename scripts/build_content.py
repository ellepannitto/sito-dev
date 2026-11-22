"""Pre-render step: turn data/*.yml and content/*.md into markdown snippets
under _generated/, which the .qmd pages pull in with {{< include >}}.

Names listed in data/people.yml are auto-linked in every generated snippet.
"""
import datetime
import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_generated"


def load(name):
    return yaml.safe_load((ROOT / "data" / f"{name}.yml").read_text()) or []


PEOPLE = load("people")


def linkify(text):
    # Two passes so a name nested inside an already-linked longer name is not
    # linked twice: first swap names for tokens (list order = priority), then
    # swap tokens for links.
    for i, p in enumerate(PEOPLE):
        text = text.replace(p["name"], f"@@PERSON{i}@@")
    for i, p in enumerate(PEOPLE):
        text = text.replace(f"@@PERSON{i}@@", f'[{p["name"]}]({p["url"]})' if p.get("url") else p["name"])
    return text


def write(name, text):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(text)


def link_buttons(links, cls):
    return " ".join(f'[{l["label"]}]({l["url"]}){{.{cls}}}' for l in links or [])


def year_cell(year, prev):
    # index layout: the year sits in a narrow left margin, shown only on the first entry of each year
    if year == prev:
        return f'::: {{.idx-year .idx-same}}\n{year}\n:::\n'
    return f'::: {{.idx-year}}\n{year}\n:::\n'


def group(plate, count, noun, items_md, by):
    # a block of entries (one year, or one category) with a plate on top; the plate is hidden in
    # the plain index layout and becomes a console display or a cabinet label on the research pages
    label = f'{count} {noun if count == 1 else noun + "s"}'
    bits = ""
    if by == "year":
        # mosaic display: top row = the year in binary, bottom row = how many entries that year
        # (in binary, right-aligned); a lit tile is a 1. Each year gets its own pair of colours.
        b = format(int(plate), "b")
        n = format(count, "b").rjust(len(b), "0")[-len(b):]
        combo = (2026 - int(plate)) % 6
        bits = (f'<span class="yp-bits combo-{combo}" title="{plate} = {b} · {count} = {format(count, "b")}">'
                + "".join(f'<i class="{"a" if d == "1" else "o"}"></i>' for d in b)
                + "".join(f'<i class="{"b" if d == "1" else "o"}"></i>' for d in n) + '</span>')
    return (
        f'::: {{.year-group .group-by-{by}}}\n'
        f'```{{=html}}\n<div class="year-plate">{bits}<span class="yp-title">{html.escape(str(plate))}</span>'
        f'<span class="yp-count">{label}</span></div>\n```\n\n'
        + "".join(items_md) + ':::\n\n'
    )


def grouped_by_year(items, render, noun):
    out = []
    for year in dict.fromkeys(i["year"] for i in items):
        block, prev = [], None
        for i in (i for i in items if i["year"] == year):
            block.append(render(i, prev))
            prev = i["year"]
        out.append(group(year, len(block), noun, block, "year"))
    md = '::: {.year-groups}\n' + "".join(out) + ':::\n'
    # number the entries across all groups (k-0 … k-4), for styles that cycle colours over the whole list
    parts = md.split('::: {.resource-item}')
    return parts[0] + "".join(f'::: {{.resource-item .k-{(i) % 5}}}' + part for i, part in enumerate(parts[1:]))


def resource_item(item, prev=None):
    desc = linkify(item["description"])
    return (
        '::: {.resource-item}\n' + year_cell(item["year"], prev) + '::: {.resource-row}\n'
        f'::: {{.resource-entry}}\n**{item["title"]}**[.]{{.t-sep}} {desc}\n:::\n\n'
        f'::: {{.resource-links}}\n{link_buttons(item.get("links"), "resource-link")}\n:::\n'
        ':::\n:::\n\n'
    )


def by_year_desc(items):
    return sorted(items, key=lambda i: i["year"], reverse=True)


def drawers(text, open_first=False):
    # Turn each "## Section" of a markdown file into a collapsible drawer.
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    out = [parts[0]]
    for n, (title, body) in enumerate(zip(parts[1::2], parts[2::2])):
        out.append(
            f'<details class="drawer drawer-{n % 5}"{" open" if open_first and n == 0 else ""}>\n'
            f'<summary><span class="drawer-label">{html.escape(title.strip())}</span>'
            '<span class="drawer-pull" aria-hidden="true"></span></summary>\n\n'
            f'::: {{.drawer-body}}\n{body.strip()}\n:::\n\n</details>\n\n'
        )
    return "".join(out)


def build_prose():
    for src in (ROOT / "content").glob("*.md"):
        write(src.name, linkify(src.read_text()))
    # About page cabinet: the intro first, then education as one drawer
    # (its headings demoted one level), then the profile sections.
    profile = linkify((ROOT / "content" / "profile.md").read_text())
    edu = linkify((ROOT / "content" / "education.md").read_text())
    edu = re.sub(r"^(#{2,5}) ", lambda m: "#" + m.group(1) + " ", edu, flags=re.M)
    about = linkify((ROOT / "content" / "about.md").read_text())
    cabinet = "## About me\n\n" + about.strip() + "\n\n## Education\n\n" + edu.strip() + "\n\n" + profile.strip() + "\n"
    write("profile_drawers.md", drawers(cabinet))


def build_resources():
    out = []
    items = by_year_desc(load("resources"))
    for cat in dict.fromkeys(i["category"] for i in items):
        block, prev = [], None
        for i in items:
            if i["category"] == cat:
                block.append(resource_item(i, prev))
                prev = i["year"]
        out.append(group(cat, len(block), "item", block, "category"))
    write("resources.md", '::: {.year-groups}\n' + "".join(out) + ':::\n')


def build_simple_list(name, noun):
    write(f"{name}.md", grouped_by_year(by_year_desc(load(name)), resource_item, noun))


def build_publications():
    write("publications.md", grouped_by_year(by_year_desc(load("publications")), publication_item, "publication"))


def ref_key(label, href, value):
    return (
        '\n```{=html}\n<span class="ref-key">'
        f'<a class="publication-link ref-open" href="{html.escape(href)}" target="_blank" rel="noopener">{label}</a>'
        f'<button type="button" class="ref-copy" data-copy="{html.escape(value)}" '
        f'title="Copy {label}" aria-label="Copy {label}">copy</button></span>\n```\n'
    )


def publication_item(pub, prev=None):
    authors = linkify(", ".join(pub["authors"]))
    if pub.get("venue"):
        where = f'. In *{pub["venue"]}*'
    elif pub.get("type"):
        where = f'. *{pub["type"]}*'
    else:
        where = ""
    # PDF: only the local copy in the assets, and only once it is there
    pdf = pub.get("pdf")
    pdf_link = [{"label": "PDF", "url": pdf}] if pdf and (ROOT / pdf.lstrip("/")).is_file() else []
    buttons = [
        ("poster", "Poster"), ("code", "Code"), ("slides", "Slides"),
        ("video", "Video"), ("project", "Supplementary"),
    ]
    others = [{"label": lbl, "url": pub[k]} for k, lbl in buttons if pub.get(k)]
    links_md = link_buttons(pdf_link, "publication-link")
    # DOI (or the paper's page): a key that opens it, with a small tab that copies it
    ref = ""
    if pub.get("doi"):
        ref = ref_key("DOI", f'https://doi.org/{pub["doi"]}', pub["doi"])
    elif pub.get("url"):
        ref = ref_key("URL", pub["url"], pub["url"])
    links_md += ref + ("\n" + link_buttons(others, "publication-link") if others else "")
    bib_toggle = bib_panel = ""
    if pub.get("bibtex"):
        bib_toggle = (
            '\n```{=html}\n<details class="publication-bibtex">'
            '<summary class="publication-link">BibTeX</summary></details>\n```\n'
        )
        bib_panel = (
            '\n```{=html}\n<div class="publication-bibtex-panel">'
            '<div class="publication-bibtex-toolbar">'
            '<button type="button" class="publication-copy-button">Copy</button>'
            '<span class="publication-copy-status" aria-live="polite"></span></div>'
            f'<pre class="publication-bibtex-content" data-bibtex-url="{html.escape(pub["bibtex"])}">'
            'Loading BibTeX...</pre></div>\n```\n'
        )
    return (
        '::: {.publication-item}\n' + year_cell(pub["year"], prev) + '::: {.publication-row}\n'
        f'::: {{.publication-entry}}\n{authors}. **{pub["title"]}**{where}.\n:::\n\n'
        f'::: {{.publication-links}}\n{links_md}\n{bib_toggle}:::\n:::\n{bib_panel}:::\n\n'
    )


def build_activities():
    items = sorted(load("activities"), key=lambda i: str(i["date_start"]), reverse=True)
    write("activities.md", '::: {.typed-sheet}\n' + "".join(
        f'::: {{.typed-entry}}\n::: {{.typed-date}}\n{i["display"]}\n:::\n\n{linkify(i["text"])}\n\n:::\n\n' for i in items
    ) + ':::\n')


def valentine_html():
    # the Valentine, drawn inline so its keys can move. The carriage (paper + platen) is HTML:
    # assets/js/valentine.js slides it one character at a time, returns it at the end of each
    # line and feeds the paper up, typing the quotes listed next to it on the page.
    s = ['<svg class="v-body" xmlns="http://www.w3.org/2000/svg" viewBox="0 84 320 106" aria-hidden="true">',
         '<path d="M40 84 H280 Q296 84 298 100 L306 166 Q308 182 292 182 H28 Q12 182 14 166 L22 100 Q24 84 40 84 Z" fill="#cf3f2e"/>',
         '<path d="M40 84 H280 Q296 84 298 100 L299 108 H21 L22 100 Q24 84 40 84 Z" fill="#b8352a"/>',
         '<circle class="v-spool" cx="92" cy="96" r="9" fill="#e2c565" stroke="#2b2e47" stroke-width="1.5"/>',
         '<circle class="v-spool" cx="228" cy="96" r="9" fill="#e2c565" stroke="#2b2e47" stroke-width="1.5"/>',
         '<rect x="140" y="90" width="40" height="8" rx="2" fill="#2b2e47"/>']
    for y, n, x0 in [(116, 11, 40), (130, 11, 46), (144, 10, 54), (158, 9, 62)]:
        for i in range(n):
            x = x0 + i * 21
            s.append(f'<g class="vk"><rect x="{x}" y="{y}" width="16" height="11" rx="3" fill="#2b2e47"/>'
                     f'<rect class="vk-cap" x="{x + 2}" y="{y + 1.5}" width="12" height="6" rx="2" fill="#4a4d6a"/></g>')
    s.append('<g class="vk vk-space"><rect x="100" y="172" width="120" height="7" rx="3.5" fill="#2b2e47"/></g></svg>')
    return ('<div class="valentine" role="button" tabindex="0" aria-label="Type the next quote">'
            '<div class="v-top"><div class="v-carriage"><div class="v-paper" aria-live="polite"><div class="v-lines"></div></div>'
            '<div class="v-platen"></div></div><span class="v-point"></span><span class="v-bell">ding</span></div>'
            + "".join(s) +
            '<div class="v-hint">click the typewriter, or a sheet</div></div>')


def build_language():
    # "Why Language?": quotes typed on sheets coming out of a Valentine typewriter;
    # "Why Linguistics?": a low bookcase with slanted coloured partitions (after Memphis furniture)
    out = ['### Why Language?\n\n_A repository of quotes or thoughts._\n\n::: {.why-language}\n',
           '```{=html}\n<div class="v-desk">' + valentine_html() + '</div>\n```\n\n::: {.typed-quotes}\n']
    for i, q in enumerate(load("quotes")):
        src = f', {q["source"]}' if q.get("source") else ""
        out.append(f'::: {{.quote-sheet .tilt-{i % 4}}}\n\u201c{q["text"]}\u201d\n\n'
                   f'::: {{.quote-by}}\n\u2014 **{q["by"]}**{src}\n:::\n:::\n\n')
    out.append(':::\n:::\n\n### Why Linguistics?\n\n_A repository of papers that inspired me during the years._\n\n'
               '::: {.bookcase}\n')
    for i, r in enumerate(load("readings")):
        out.append(f'::: {{.shelf-cell .sc-{i % 4}}}\n::: {{.book-year}}\n{r["year"]}\n:::\n\n'
                   f'**{r["title"]}**\n\n{r["authors"]} *{r["venue"]}*\n\n'
                   f'{link_buttons(r.get("links"), "book-link")}\n:::\n\n')
    out.append(':::\n')
    write("language.md", "".join(out))


def build_dissemination():
    # a board of small Olivetti-style posters: a geometric picture with a big year on top,
    # the caption underneath; the Penne Amiche letters are envelopes
    intro = (ROOT / "content" / "dissemination_intro.md").read_text().strip()
    out = [linkify(intro), '\n\n::: {.poster-board}\n']
    for i, d in enumerate(load("dissemination")):
        cls = f'.poster .pv-{i % 6}' + (' .poster-big' if d.get("big") else '')
        body = [f'::: {{.poster-title}}\n{d["title"]}\n:::\n\n', linkify(d["text"]) + '\n\n']
        if d.get("steps"):
            body.append("".join(f'- {linkify(s)}\n' for s in d["steps"]) + '\n')
        if d.get("letters"):
            env = "".join(
                f'<a class="envelope" href="{html.escape(l["url"])}"><span class="env-stamp"></span>'
                f'<span class="env-label">{html.escape(l["label"])}</span></a>' for l in d["letters"])
            body.append(f'```{{=html}}\n<div class="envelopes">{env}</div>\n```\n\n')
        if d.get("links"):
            body.append(link_buttons(d["links"], "poster-link") + '\n\n')
        out.append(f'::: {{{cls}}}\n::: {{.poster-art}}\n::: {{.poster-year}}\n{d["year"]}\n:::\n:::\n\n'
                   f'::: {{.poster-body}}\n{"".join(body)}:::\n:::\n\n')
    out.append(':::\n')
    write("dissemination.md", "".join(out))


if __name__ == "__main__":
    build_prose()
    build_resources()
    build_simple_list("teaching", "course")
    build_simple_list("talks", "talk")
    build_publications()
    build_activities()
    build_language()
    build_dissemination()
