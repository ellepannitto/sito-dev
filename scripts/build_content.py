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


# link buttons are coloured by what they point to, not by their position
LINK_KIND = {
    "paper": ["paper", "pdf", "html", "supplementary"],
    "code": ["code", "github", "repository", "pypi", "dataset", "zenodo", "website"],
    "materials": ["slides", "slides and notebooks", "materials", "course materials", "video"],
    "event": ["event flyer"],
    "ref": ["doi", "record", "bibtex"],
}


def link_kind(label):
    l = label.strip().lower()
    return next((k for k, labels in LINK_KIND.items() if l in labels), "ref")


def link_buttons(links, cls):
    return " ".join(f'[{l["label"]}]({l["url"]}){{.{cls} .lk-{link_kind(l["label"])}}}' for l in links or [])


def resource_item(item):
    desc = linkify(item["description"])
    return (
        '::: {.resource-item}\n::: {.resource-row}\n'
        f'::: {{.resource-entry}}\n**{item["title"]}** ({item["year"]}). {desc}\n:::\n\n'
        f'::: {{.resource-links}}\n{link_buttons(item.get("links"), "resource-link")}\n:::\n'
        ':::\n:::\n\n'
    )


def by_year_desc(items):
    return sorted(items, key=lambda i: i["year"], reverse=True)


# drawer colour = area of the site (same colour, same meaning everywhere)
DRAWER_AREA = {
    "About me": "ink", "Education": "teaching", "Research Interests": "research",
    "Supervision": "teaching", "Academic Service": "community",
    "Academic Collaborations": "community", "Skills": "nav",
}


def drawers(text, open_first=False):
    # Turn each "## Section" of a markdown file into a collapsible drawer.
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    out = [parts[0]]
    for n, (title, body) in enumerate(zip(parts[1::2], parts[2::2])):
        out.append(
            f'<details class="drawer area-{DRAWER_AREA.get(title.strip(), "ink")} knob-{n % 2}"{" open" if open_first and n == 0 else ""}>\n'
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
        out.append(f"## {cat}\n\n")
        out += [resource_item(i) for i in items if i["category"] == cat]
    write("resources.md", "".join(out))


def build_simple_list(name):
    write(f"{name}.md", "".join(resource_item(i) for i in by_year_desc(load(name))))


def build_publications():
    out, current = [], None
    for pub in by_year_desc(load("publications")):
        if pub["year"] != current:
            current = pub["year"]
            out.append(f"## {current}\n\n")
        authors = linkify(", ".join(pub["authors"]))
        if pub.get("venue"):
            where = f'. In *{pub["venue"]}*'
        elif pub.get("type"):
            where = f'. *{pub["type"]}*'
        else:
            where = ""
        buttons = [
            ("pdf", "PDF"), ("code", "Code"), ("slides", "Slides"),
            ("video", "Video"), ("project", "Supplementary"),
        ]
        links = [{"label": lbl, "url": pub[k]} for k, lbl in buttons if pub.get(k)]
        if pub.get("doi"):
            links.insert(1 if pub.get("pdf") else 0, {"label": "DOI", "url": f'https://doi.org/{pub["doi"]}'})
        links_md = link_buttons(links, "publication-link")
        bib_toggle = bib_panel = ""
        if pub.get("bibtex"):
            bib_toggle = (
                '\n```{=html}\n<details class="publication-bibtex">'
                '<summary class="publication-link lk-ref">BibTeX</summary></details>\n```\n'
            )
            bib_panel = (
                '\n```{=html}\n<div class="publication-bibtex-panel">'
                '<div class="publication-bibtex-toolbar">'
                '<button type="button" class="publication-copy-button">Copy</button>'
                '<span class="publication-copy-status" aria-live="polite"></span></div>'
                f'<pre class="publication-bibtex-content" data-bibtex-url="{html.escape(pub["bibtex"])}">'
                'Loading BibTeX...</pre></div>\n```\n'
            )
        out.append(
            '::: {.publication-item}\n::: {.publication-row}\n'
            f'::: {{.publication-entry}}\n{authors} ({pub["year"]}). **{pub["title"]}**{where}.\n:::\n\n'
            f'::: {{.publication-links}}\n{links_md}\n{bib_toggle}:::\n:::\n{bib_panel}:::\n\n'
        )
    write("publications.md", "".join(out))


def build_activities():
    items = sorted(load("activities"), key=lambda i: str(i["date_start"]), reverse=True)
    write("activities.md", "".join(f'**{i["display"]}**: {linkify(i["text"])}\n\n' for i in items))


if __name__ == "__main__":
    build_prose()
    build_resources()
    build_simple_list("teaching")
    build_simple_list("talks")
    build_publications()
    build_activities()
