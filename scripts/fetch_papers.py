#!/usr/bin/env python3
"""Download the PDF of every paper in data/publications.yml into assets/papers/.

Run it from the site folder:  .venv/bin/python scripts/fetch_papers.py
For each entry with a `pdf: /assets/papers/<name>.pdf` that is not there yet, it uses `pdf_source`:
  - a direct link to a PDF is downloaded as is;
  - "doi" (or a landing page) is opened and the PDF is found through the page's
    `citation_pdf_url` tag (ACL Anthology, HAL, Frontiers, OJS journals, ...);
  - "manual" is skipped: save that PDF yourself under the given name.
Files that are not real PDFs (paywalls, login pages) are not saved and are listed at the end.
"""
import re
import sys
import urllib.request
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import yaml

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) fetch_papers/1.0", "Accept": "text/html,application/pdf,*/*"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.geturl(), r.headers.get("Content-Type", ""), r.read()


def find_pdf(url):
    final, ctype, body = get(url)
    if body[:5] == b"%PDF-":
        return body
    m = re.match(r"(https://aclanthology\.org/[^/]+)/?$", final)
    if m:
        return find_pdf(m.group(1) + ".pdf")
    page = body.decode("utf-8", "ignore")
    m = re.search(r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)', page) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']citation_pdf_url', page)
    if m:
        _, _, pdf = get(urljoin(final, unescape(m.group(1))))
        if pdf[:5] == b"%PDF-":
            return pdf
    raise ValueError(f"no PDF found at {final}")


def main():
    pubs = yaml.safe_load((ROOT / "data/publications.yml").read_text())
    failed = []
    for p in pubs:
        dest, src = p.get("pdf"), p.get("pdf_source")
        if not dest or not dest.startswith("/assets/papers/") or not src:
            continue
        out = ROOT / dest.lstrip("/")
        if out.is_file():
            continue
        if src == "manual":
            failed.append((out.name, "save it by hand"))
            continue
        url = f'https://doi.org/{p["doi"]}' if src == "doi" else src
        try:
            data = find_pdf(url)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            print(f"ok    {out.name}  ({len(data) // 1024} KB)")
        except Exception as e:  # noqa: BLE001
            failed.append((out.name, f"{url}: {e}"))
            print(f"FAIL  {out.name}")
    if failed:
        print("\nStill missing (the site shows no PDF key for these until the file is there):")
        for name, why in failed:
            print(f"  {name}: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
