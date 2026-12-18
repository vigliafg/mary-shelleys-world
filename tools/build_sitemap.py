#!/usr/bin/env python3
"""Generate sitemap.xml for the public pages.

Usage:
    SITE_URL=https://your-domain.example python3 tools/build_sitemap.py

Only public site pages are included: the root pages, start/mary/about,
works/essays detail pages and the Italian counterparts. Source reading HTML
under documenti/ and the reader query URLs are excluded.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def public_pages() -> list[Path]:
    pages: list[Path] = []
    for rel in ("index.html", "start/index.html", "mary-shelley/index.html", "about/index.html", "works.html", "essays.html", "bibliography.html", "reader.html"):
        pages.append(ROOT / rel)
    for folder in ("works", "essays"):
        pages.extend(sorted((ROOT / folder).glob("*/index.html")))
    for rel in ("index.html", "inizia/index.html", "mary-shelley/index.html", "metodo/index.html", "opere.html", "saggi.html", "bibliografia.html", "lettore.html"):
        pages.append(ROOT / "it" / rel)
    for folder in ("opere", "saggi"):
        pages.extend(sorted((ROOT / "it" / folder).glob("*/index.html")))
    return [p for p in pages if p.is_file()]


def main() -> None:
    base = os.environ.get("SITE_URL", "").rstrip("/")
    if not base:
        raise SystemExit("Set SITE_URL, e.g. SITE_URL=https://example.org python3 tools/build_sitemap.py")
    pages = public_pages()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for page in pages:
        rel = page.relative_to(ROOT).as_posix()
        clean = rel[:-len("index.html")] if rel.endswith("index.html") else rel[:-len(".html")] if rel.endswith(".html") else rel
        url = base + "/" + clean
        lines.append("  <url><loc>" + url + "</loc></url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote sitemap.xml with {len(pages)} URLs")


if __name__ == "__main__":
    main()
