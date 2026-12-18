#!/usr/bin/env python3
"""Normalize data/essays.json and data/works.json for the static site.

Phase 0:
- resolve file paths that differ only by typographic apostrophes
- drop duplicate records sharing an identifier and the same title
- normalize licence and type values
- assign stable URL slugs to essays
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAYS = ROOT / "data" / "essays.json"

TYPE_MAP = {
    "article": "article",
    "recensione": "review",
    "book": "book",
    "libro": "book",
    "book-chapter": "book-chapter",
    "edizione critica": "critical-edition",
    "biografia critica": "critical-biography",
    "voce biografica": "reference-entry",
    "biografia": "biography",
    "studio critico": "critical-study",
    "saggio introduttivo": "introductory-essay",
    "monografia": "monograph",
    "raccolta racconti": "short-story-collection",
    "guida lettura": "reading-guide",
    "novella": "novella",
    "dramma": "drama",
    "pamphlet": "pamphlet",
}

LICENSE_MAP = {
    "": "unspecified",
    "open access": "open-access",
    "pubblico dominio": "public-domain",
    "public domain": "public-domain",
    "public-domain": "public-domain",
    "cc-by": "cc-by",
    "cc-by-sa": "cc-by-sa",
    "cc-by-nd": "cc-by-nd",
    "cc-by-nc": "cc-by-nc",
    "cc-by-nc-sa": "cc-by-nc-sa",
    "cc-by-nc-nd": "cc-by-nc-nd",
    "copyright": "copyright",
    "other-oa": "other-oa",
}


def norm_title(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").lower()
    value = value.replace("’", "'").replace("‘", "'")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.replace("’", "-").replace("'", "-")
    value = re.sub(r"[^A-Za-z0-9]+", "-", value)
    return re.sub(r"-+", "-", value).strip("-").lower()


def resolve_file(path: str) -> str:
    if not path or path.startswith(("http://", "https://")):
        return path
    if (ROOT / path).exists():
        return path
    target = ROOT / path
    folder = target.parent
    if not folder.is_dir():
        return path
    wanted = target.name.replace("’", "'").replace("‘", "'")
    for candidate in sorted(folder.iterdir()):
        if candidate.is_file() and candidate.name.replace("’", "'").replace("‘", "'") == wanted:
            return candidate.relative_to(ROOT).as_posix()
    return path


def file_hash(path: str) -> str | None:
    if not path or path.startswith(("http://", "https://")):
        return None
    full = ROOT / path
    if not full.is_file():
        return None
    return hashlib.sha256(full.read_bytes()).hexdigest()


def main() -> None:
    essays = json.loads(ESSAYS.read_text(encoding="utf-8"))
    changed_files = 0
    changed_licenses = 0
    changed_types = 0

    for item in essays:
        # Drop repository cover-page / metadata boilerplate that is not an abstract.
        noise_markers = ("HAL Id:", "HAL is a multi-disciplinary", "e-Publications@", "ePublications@", "e-ISSN:", "SVEN ANDERS JOHANSSON")
        for field in ("desc_en", "desc_it", "desc"):
            value = item.get(field) or ""
            if any(marker in value for marker in noise_markers):
                item[field] = ""
        # Correct a DOI collision found during Phase 2 review: the Leaves DOI
        # belongs to Clément Hummel (2020), not to Hageman's Excursions article.
        if item.get("authors") == "Andrew C. Hageman" and item.get("title", "").startswith("Dismembering the Cautionary"):
            item["doi"] = "https://doi.org/10.20919/exs.4.2013.161"
        old_file = item.get("file", "")
        new_file = resolve_file(old_file)
        if new_file != old_file:
            changed_files += 1
            item["file"] = new_file

        old_license = (item.get("license") or "").strip()
        new_license = LICENSE_MAP.get(old_license.lower(), old_license or "unspecified")
        if new_license != old_license:
            changed_licenses += 1
        item["license"] = new_license

        old_type = (item.get("type") or "").strip()
        new_type = TYPE_MAP.get(old_type.lower(), old_type or "article")
        if new_type != old_type:
            changed_types += 1
        item["type"] = new_type

    # Deduplicate records that share an identifier *and* the same title.
    # Same-PDF/different-title records are legitimate distinct items (e.g. a
    # collection reused for another article); same-DOI/different-title records
    # are data errors worth keeping visible rather than silently deleting.
    kept: list[dict] = []
    seen: dict[tuple, int] = {}
    removed: list[tuple[int, str]] = []
    doi_collisions: list[tuple[str, str, str]] = []

    for idx, item in enumerate(essays):
        if not item.get("slug"):
            pass
        title = norm_title(item.get("title", ""))
        identifiers: list[tuple[str, str]] = []
        doi = (item.get("doi") or "").strip().lower()
        if doi:
            identifiers.append(("doi", doi))
        file_value = (item.get("file") or "").strip()
        if file_value.startswith(("http://", "https://")):
            identifiers.append(("url", file_value))
        else:
            digest = file_hash(file_value)
            if digest:
                identifiers.append(("sha256", digest))

        duplicate_of = None
        for ident in identifiers:
            key = (ident[0], ident[1], title)
            if key in seen:
                duplicate_of = seen[key]
                break
        if duplicate_of is None and identifiers:
            # Warn when a DOI/URL/file is reused with a different title.
            for ident in identifiers:
                for (kind, value, _seen_title), old_idx in seen.items():
                    if (kind, value) == ident:
                        old_item = kept[old_idx] if old_idx < len(kept) else None
                        if old_item and kind == "doi":
                            doi_collisions.append((value, old_item.get("title", ""), item.get("title", "")))
                        break

        if duplicate_of is not None:
            old_item = kept[duplicate_of]
            # Fill any missing fields on the kept record.
            for field, value in item.items():
                if value and not old_item.get(field):
                    old_item[field] = value
            removed.append((idx, duplicate_of))
            continue

        for ident in identifiers:
            seen[(ident[0], ident[1], title)] = len(kept)
        kept.append(item)

    print(f"essays: {len(essays)} -> {len(kept)} after removing {len(removed)} duplicates")
    print(f"fixed file paths: {changed_files}; licenses normalized: {changed_licenses}; types normalized: {changed_types}")
    if removed:
        for idx, target in removed:
            print(f"  removed duplicate #{idx} (same record as #{target}): {essays[idx].get('title','')[:70]}")
    if doi_collisions:
        print("same DOI with different titles (kept both):")
        for doi, a, b in doi_collisions:
            print(f"  {doi}\n    - {a[:70]}\n    - {b[:70]}")

    # Stable, unique slugs.
    used: dict[str, int] = {}
    for idx, item in enumerate(kept):
        base = slugify(f"{item.get('title', '')} {item.get('year', '')}")
        if len(base) < 3:
            base = "essay-" + hashlib.sha1(
                (item.get("title", "") + item.get("authors", "") + str(item.get("year", ""))).encode("utf-8")
            ).hexdigest()[:10]
        base = base[:80].strip("-")
        if base in used:
            used[base] += 1
            slug = f"{base}-{used[base]}"
        else:
            used[base] = 1
            slug = base
        item["slug"] = slug
        item["id"] = slug

    ESSAYS.write_text(json.dumps(kept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {ESSAYS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
