#!/usr/bin/env python3
"""Build data/fulltext.json.gz from local PDF, EPUB and TXT essay files.

Used by the optional full-text search on the essays catalogue. The output is
a gzip-compressed JSON mapping essay slug -> normalized text.
"""
from __future__ import annotations

import gzip
import html
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAYS = ROOT / "data" / "essays.json"
OUTPUT = ROOT / "data" / "fulltext.json.gz"
OCR_DIR = ROOT / "data" / "ocr"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def ocr_pdf(path: Path, slug: str) -> str:
    """OCR a scanned PDF with pdftoppm + tesseract, caching the result."""
    cache = OCR_DIR / f"{slug}.txt"
    if cache.is_file():
        return cache.read_text(encoding="utf-8", errors="ignore")
    if not shutil.which("pdftoppm") or not shutil.which("tesseract"):
        return ""
    pages: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ms-ocr-") as tmp:
        prefix = Path(tmp) / "page"
        subprocess.run(
            ["pdftoppm", "-r", "200", "-png", str(path), str(prefix)],
            capture_output=True,
            check=False,
        )
        images = list(Path(tmp).glob("page-*.png"))
        def page_num(image: Path) -> int:
            m = re.search(r"(\d+)$", image.stem)
            return int(m.group(1)) if m else 0
        for image in sorted(images, key=page_num):
            proc = subprocess.run(
                ["tesseract", str(image), "stdout", "-l", "eng"],
                capture_output=True,
                check=False,
            )
            pages.append(proc.stdout.decode("utf-8", "ignore"))
    text = norm(" ".join(pages))
    if text:
        OCR_DIR.mkdir(parents=True, exist_ok=True)
        cache.write_text(text + "\n", encoding="utf-8")
    return text


def strip_html(markup: str) -> str:
    markup = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", markup, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", markup)
    return html.unescape(text)


def extract(path: Path, slug: str) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        if not shutil.which("pdftotext"):
            return ""
        proc = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True)
        text = proc.stdout.decode("utf-8", "ignore")
        if norm(text):
            return text
        return ocr_pdf(path, slug)
    if suffix == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".epub":
        parts: list[str] = []
        try:
            with zipfile.ZipFile(path) as zf:
                for name in sorted(zf.namelist()):
                    if not name.lower().endswith((".xhtml", ".html", ".htm")):
                        continue
                    if "nav" in Path(name).name.lower() or "toc" in Path(name).name.lower():
                        continue
                    raw = zf.read(name).decode("utf-8", "ignore")
                    parts.append(strip_html(raw))
        except zipfile.BadZipFile:
            return ""
        return " ".join(parts)
    if suffix in (".html", ".htm"):
        return strip_html(path.read_text(encoding="utf-8", errors="ignore"))
    return ""


def main() -> None:
    essays = json.loads(ESSAYS.read_text(encoding="utf-8"))
    index: dict[str, str] = {}
    counts = {"pdf": 0, "epub": 0, "txt": 0, "other": 0, "empty": 0}
    for item in essays:
        slug = item.get("slug")
        rel = item.get("file", "")
        if not slug or not rel or rel.startswith(("http://", "https://")):
            continue
        path = ROOT / rel
        if not path.is_file():
            continue
        suffix = path.suffix.lower().lstrip(".")
        text = norm(extract(path, slug))
        if text:
            index[slug] = text
            counts[suffix if suffix in counts else "other"] += 1
        else:
            counts["empty"] += 1
    payload = json.dumps(index, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
    with OUTPUT.open("wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9, mtime=0) as gz:
            gz.write(payload)
    print(f"fulltext: {len(index)} texts, {len(payload) / 1048576:.2f} MB raw, {OUTPUT.stat().st_size / 1048576:.2f} MB gz")
    print("  by format:", counts)


if __name__ == "__main__":
    main()
