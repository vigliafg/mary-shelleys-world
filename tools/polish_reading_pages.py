#!/usr/bin/env python3
"""Polish generated static reading pages (documenti/opere/lettura/PG*.html).

- convert literal Markdown-like `_text_` emphasis to <em>
- replace `* * *` separators with a styled <hr>
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
READING_DIR = ROOT / "documenti" / "opere" / "lettura"


def polish(html: str) -> str:
    if 'rel="icon"' not in html:
        html = html.replace("</head>", '<link rel="icon" href="../../../favicon.svg" type="image/svg+xml">\n</head>')
    start = html.find('<div class="txt-content">')
    if start < 0:
        return html
    end = html.find("</div>", start)
    if end < 0:
        return html
    prefix, body, suffix = html[:start], html[start:end], html[end:]
    body = re.sub(r"<p>\s*(?:\*\s*){3,}</p>", '<hr class="txt-rule">', body)
    body = re.sub(r"_([^_<>\n]{1,120})_", r"<em>\1</em>", body, flags=re.S)
    body = body.replace("THE END.", '<span class="txt-end">THE END.</span>')
    return prefix + body + suffix


def main() -> None:
    changed = 0
    for path in sorted(READING_DIR.glob("PG*.html")):
        original = path.read_text(encoding="utf-8")
        updated = polish(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"polished {changed} reading pages")


if __name__ == "__main__":
    main()
