# Ludovica Pannitto — personal website

Built with [Quarto](https://quarto.org).

- `*.qmd` — pages
- `data/*.yml` — publications, talks, teaching, resources, activities, and `people.yml` (names auto-linked everywhere)
- `content/*.md` — long-form prose (about, education, dissemination, language)
- `scripts/build_content.py` — pre-render step that turns the above into `_generated/*.md`
- `assets/` — CSS, JS, BibTeX files, PDFs, images

## Local development

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# on a fresh clone, generate the snippets once (quarto includes need them to exist)
.venv/bin/python scripts/build_content.py
quarto preview
```
