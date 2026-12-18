#!/usr/bin/env python3
"""Fill data/abstract_translations_it.json for essays whose Italian abstract
falls back to the English/original text.

The script is resumable: existing translations are kept and only missing slugs
are sent to the Google Translate public endpoint. Review the drafts before
publishing them as final editorial translations.
"""
from __future__ import annotations

import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAYS = ROOT / "data" / "essays.json"
OUT = ROOT / "data" / "abstract_translations_it.json"


def translate(text: str) -> str:
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=it&dt=t&q=" + urllib.parse.quote(text)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
            return "".join(segment[0] for segment in data[0] if segment and segment[0]).strip()
        except Exception:
            if attempt == 5:
                raise
            time.sleep(3 * (attempt + 1) + random.random())
    return ""


def main() -> None:
    essays = json.loads(ESSAYS.read_text(encoding="utf-8"))
    translations = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {}
    todo = [
        item for item in essays
        if item.get("slug") not in translations
        and (item.get("desc_en") or "").strip() == (item.get("desc_it") or "").strip()
        and (item.get("desc_en") or "").strip()
    ]
    print(f"missing translations: {len(todo)}")
    for index, item in enumerate(todo, 1):
        translations[item["slug"]] = translate(item.get("desc_en") or item.get("desc", ""))
        if index % 20 == 0:
            print(f"  {index}/{len(todo)}")
    OUT.write_text(json.dumps(translations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(translations)} entries to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
