#!/usr/bin/env python3
"""Build the bilingual static pages for Mary Shelley's World.

Phase 0 + Phase 1:
- regenerate home, works, essays from data/*.json
- generate work pages (/works/<id>/) and essay pages (/essays/<slug>/)
- generate Start here and Mary Shelley pages
- clean up the bibliography page (links, language, scraping artifacts)
- validate local links and file references
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlencode, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = os.environ.get("SITE_URL", "https://mary-shelleys-world.pages.dev").rstrip("/")
METRICS_ENDPOINT = os.environ.get("METRICS_ENDPOINT", "https://mary-shelleys-world-metrics.vigliafg.workers.dev/collect").strip()


def abs_url(page_path: str) -> str:
    clean = page_path
    if clean.endswith("index.html"):
        clean = clean[:-len("index.html")]
    elif clean.endswith(".html"):
        clean = clean[:-len(".html")]
    return SITE_URL + "/" + clean.lstrip("/")

WORKS = json.loads((ROOT / "data" / "works.json").read_text(encoding="utf-8"))
ESSAYS = json.loads((ROOT / "data" / "essays.json").read_text(encoding="utf-8"))
READING_PATHS = json.loads((ROOT / "data" / "paths.json").read_text(encoding="utf-8")).get("paths", [])
DOSSIERS = json.loads((ROOT / "data" / "dossiers.json").read_text(encoding="utf-8"))
ABS_IT_PATH = ROOT / "data" / "abstract_translations_it.json"
ABSTRACT_TRANSLATIONS = json.loads(ABS_IT_PATH.read_text(encoding="utf-8")) if ABS_IT_PATH.is_file() else {}

PAGE_PATHS = {
    "home": {"en": "index.html", "it": "it/index.html"},
    "start": {"en": "start/index.html", "it": "it/inizia/index.html"},
    "mary": {"en": "mary-shelley/index.html", "it": "it/mary-shelley/index.html"},
    "works": {"en": "works.html", "it": "it/opere.html"},
    "essays": {"en": "essays.html", "it": "it/saggi.html"},
    "bib": {"en": "bibliography.html", "it": "it/bibliografia.html"},
    "reader": {"en": "reader.html", "it": "it/lettore.html"},
    "about": {"en": "about/index.html", "it": "it/metodo/index.html"},
}

WORK_GROUPS_EN = {
    "Romanzi": "Novels",
    "Viaggi": "Travel narratives",
    "Teatro per l'infanzia": "Children’s drama",
    "Racconti": "Short stories",
    "Curatele e biografie": "Edited works and biographies",
}

ESSAY_GROUP_ORDER = [
    "Recensioni e saggi ottocento",
    "Studi critici e biografie",
    "Voci biografiche",
    "Frankenstein",
    "The Last Man",
    "Valperga",
    "Mathilda",
    "Lodore",
    "Perkin Warbeck",
    "Falkner",
    "Proserpine e Midas",
    "History of a Six Weeks' Tour",
    "Rambles in Germany and Italy",
    "Tales and Stories",
    "Studi generali",
]

ESSAY_GROUP_EN = {
    "Recensioni e saggi ottocento": "Nineteenth-century reviews",
    "Studi critici e biografie": "Critical studies and biographies",
    "Voci biografiche": "Biographical entries",
    "Frankenstein": "Frankenstein",
    "The Last Man": "The Last Man",
    "Valperga": "Valperga",
    "Mathilda": "Mathilda",
    "Lodore": "Lodore",
    "Perkin Warbeck": "Perkin Warbeck",
    "Falkner": "Falkner",
    "Proserpine e Midas": "Proserpine and Midas",
    "History of a Six Weeks' Tour": "History of a Six Weeks’ Tour",
    "Rambles in Germany and Italy": "Rambles in Germany and Italy",
    "Tales and Stories": "Tales and Stories",
    "Studi generali": "General studies",
}

WORK_ESSAY_GROUP = {
    "frankenstein": "Frankenstein",
    "last-man": "The Last Man",
    "valperga": "Valperga",
    "mathilda": "Mathilda",
    "lodore": "Lodore",
    "perkin": "Perkin Warbeck",
    "falkner": "Falkner",
    "proserpine": "Proserpine e Midas",
    "sixweeks": "History of a Six Weeks' Tour",
    "rambles": "Rambles in Germany and Italy",
    "tales": "Tales and Stories",
}

GROUP_WORK = {v: k for k, v in WORK_ESSAY_GROUP.items()}

TYPE_LABELS = {
    "en": {
        "article": "Article",
        "review": "Review",
        "book": "Book",
        "book-chapter": "Book chapter",
        "critical-edition": "Critical edition",
        "critical-biography": "Critical biography",
        "reference-entry": "Biographical entry",
        "biography": "Biography",
        "critical-study": "Critical study",
        "introductory-essay": "Introductory essay",
        "monograph": "Monograph",
        "short-story-collection": "Short-story collection",
        "reading-guide": "Reading guide",
        "novella": "Novella",
        "drama": "Drama",
        "pamphlet": "Pamphlet",
        "thesis": "Thesis",
    },
    "it": {
        "article": "Articolo",
        "review": "Recensione",
        "book": "Libro",
        "book-chapter": "Capitolo di libro",
        "critical-edition": "Edizione critica",
        "critical-biography": "Biografia critica",
        "reference-entry": "Voce biografica",
        "biography": "Biografia",
        "critical-study": "Studio critico",
        "introductory-essay": "Saggio introduttivo",
        "monograph": "Monografia",
        "short-story-collection": "Raccolta di racconti",
        "reading-guide": "Guida di lettura",
        "novella": "Novella",
        "drama": "Dramma",
        "pamphlet": "Pamphlet",
        "thesis": "Tesi",
    },
}

LICENSE_LABELS = {
    "en": {
        "unspecified": "Licence not specified",
        "open-access": "Open access",
        "public-domain": "Public domain",
        "cc-by": "CC BY",
        "cc-by-sa": "CC BY-SA",
        "cc-by-nd": "CC BY-ND",
        "cc-by-nc": "CC BY-NC",
        "cc-by-nc-sa": "CC BY-NC-SA",
        "cc-by-nc-nd": "CC BY-NC-ND",
        "copyright": "Copyright",
        "other-oa": "Other open access",
    },
    "it": {
        "unspecified": "Licenza non specificata",
        "open-access": "Open access",
        "public-domain": "Pubblico dominio",
        "cc-by": "CC BY",
        "cc-by-sa": "CC BY-SA",
        "cc-by-nd": "CC BY-ND",
        "cc-by-nc": "CC BY-NC",
        "cc-by-nc-sa": "CC BY-NC-SA",
        "cc-by-nc-nd": "CC BY-NC-ND",
        "copyright": "Copyright",
        "other-oa": "Altro open access",
    },
}

UI = {
    "en": {
        "skip": "Skip to content",
        "nav_label": "Site sections",
        "nav_start": "Start here",
        "nav_works": "Works",
        "nav_essays": "Essays",
        "nav_bib": "Bibliography",
        "lang_link": "Italiano",
        "footer_line": "The works, reviews and critical studies of Mary Wollstonecraft Shelley, gathered in a digital library.",
        "footer_sections": "Sections",
        "footer_sources": "Sources",
        "footer_legal": "Covers: Project Gutenberg editions, public domain. Essays: public domain and open access, with licences recorded in the catalogue. The bibliography follows Wikipedia’s “Mary Shelley bibliography”, CC BY-SA 4.0. Updated 18 December 2026.",
        "start": "Start here",
        "works": "Works",
        "essays": "Essays",
        "bibliography": "Bibliography",
        "home": "Home",
        "breadcrumb": "Breadcrumb",
        "read": "Read",
        "download": "Download",
        "details": "Details",
        "all": "All",
        "years": "Years",
        "work": "Work",
        "group": "Work or section",
        "search_label": "Search title, author or description",
        "search_placeholder": "Frankenstein, Rossetti, plague…",
        "filter_group": "Filter by work or section",
        "filter_year": "Year",
        "filter_type": "Type",
        "filter_license": "Licence",
        "sort": "Sort",
        "sort_catalog": "Catalogue order",
        "sort_year_desc": "Newest first",
        "sort_year_asc": "Oldest first",
        "sort_title": "Title A–Z",
        "all_years": "All years",
        "all_types": "All types",
        "all_licenses": "All licences",
        "all_essays": "All essays",
        "one_essay": "1 essay",
        "many_essays": " essays",
        "no_results": "No essays match these filters.",
        "abstract": "Abstract",
        "abstract_other": "Abstract in Italian",
        "how_to_cite": "How to cite",
        "copy": "Copy",
        "copied": "Copied",
        "bibtex": "BibTeX",
        "ris": "RIS",
        "editions": "Editions and texts",
        "critical": "Critical resources",
        "all_works": "All works",
        "all_essays_link": "All essays",
        "see_all_essays": "See all essays on",
        "reviews": "Early reviews",
        "recent_studies": "Recent studies",
        "no_critical": "No critical studies are indexed for this work yet.",
        "related_essays": "Related essays",
        "open_resource": "Open resource",
        "open_edition": "Open edition",
        "back_works": "Back to the works",
        "back_essays": "Back to the essays",
        "work_page": "Work page",
        "work_details": "Editions, notes and critical resources →",
        "read_pdf": "Read PDF",
        "read_epub": "Read EPUB",
        "read_txt": "Read text",
        "download_pdf": "Download PDF",
        "download_epub": "Download EPUB",
        "download_txt": "Download TXT",
        "editions_note_title": "About the editions",
        "frankenstein_note": "The collection includes the first edition of 1818, the revised edition of 1831, the older Project Gutenberg edition and the three-volume French translation of 1832. The 1831 text is the one most readers know today; the 1818 edition is the novel as it first appeared anonymously.",
        "works_lead": "Fifteen titles in twenty-eight volumes, from first editions to French translations.",
        "essays_lead": "Contributions: nineteenth-century reviews, critical studies and contemporary research.",
        "essays_note": "Descriptions quote the original abstracts, in English or in the language of publication.",
        "works_note_title": "Not available from Project Gutenberg",
        "works_note": "The catalogue lists two editions of Frankenstein without text files: eBook 6542, still under copyright, and eBook 20038, which is an audiobook. They are excluded from the volume count.",
        "bibliography": "Bibliography",
        "in_this_section": "In this section",
    },
    "it": {
        "skip": "Vai al contenuto",
        "nav_label": "Sezioni del sito",
        "nav_start": "Inizia da qui",
        "nav_works": "Opere",
        "nav_essays": "Saggi",
        "nav_bib": "Bibliografia",
        "lang_link": "English",
        "footer_line": "Le opere, le recensioni e gli studi critici di Mary Wollstonecraft Shelley, riuniti in una biblioteca digitale.",
        "footer_sections": "Sezioni",
        "footer_sources": "Fonti",
        "footer_legal": "Copertine: edizioni Project Gutenberg, pubblico dominio. Saggi: pubblico dominio e accesso aperto, con licenza indicata nel catalogo. La bibliografia segue la voce «Mary Shelley bibliography» di Wikipedia, CC BY-SA 4.0. Aggiornato il 18 dicembre 2026.",
        "start": "Inizia da qui",
        "works": "Opere",
        "essays": "Saggi",
        "bibliography": "Bibliografia",
        "home": "Home",
        "breadcrumb": "Percorso",
        "read": "Leggi",
        "download": "Scarica",
        "details": "Scheda",
        "all": "Tutti",
        "years": "Anni",
        "work": "Opera",
        "group": "Opera o sezione",
        "search_label": "Cerca nel titolo, nell’autore o nella descrizione",
        "search_placeholder": "Frankenstein, Rossetti, peste…",
        "filter_group": "Filtra per opera o sezione",
        "filter_year": "Anno",
        "filter_type": "Tipo",
        "filter_license": "Licenza",
        "sort": "Ordina",
        "sort_catalog": "Ordine del catalogo",
        "sort_year_desc": "Più recenti",
        "sort_year_asc": "Più vecchi",
        "sort_title": "Titolo A–Z",
        "all_years": "Tutti gli anni",
        "all_types": "Tutti i tipi",
        "all_licenses": "Tutte le licenze",
        "all_essays": "Tutti i saggi",
        "one_essay": "1 saggio",
        "many_essays": " saggi",
        "no_results": "Nessun saggio corrisponde a questi filtri.",
        "abstract": "Abstract",
        "abstract_other": "Abstract in inglese",
        "how_to_cite": "Come citare",
        "copy": "Copia",
        "copied": "Copiato",
        "bibtex": "BibTeX",
        "ris": "RIS",
        "editions": "Edizioni e testi",
        "critical": "Risorse critiche",
        "all_works": "Tutte le opere",
        "all_essays_link": "Tutti i saggi",
        "see_all_essays": "Vedi tutti i saggi su",
        "reviews": "Recensioni storiche",
        "recent_studies": "Studi recenti",
        "no_critical": "Non ci sono ancora saggi critici indicizzati per quest’opera.",
        "related_essays": "Saggi correlati",
        "open_resource": "Apri la risorsa",
        "open_edition": "Apri l’edizione",
        "back_works": "Torna alle opere",
        "back_essays": "Torna ai saggi",
        "work_page": "Scheda dell’opera",
        "work_details": "Edizioni, notizie e risorse critiche →",
        "read_pdf": "Leggi PDF",
        "read_epub": "Leggi EPUB",
        "read_txt": "Leggi testo",
        "download_pdf": "Scarica PDF",
        "download_epub": "Scarica EPUB",
        "download_txt": "Scarica TXT",
        "editions_note_title": "Le edizioni",
        "frankenstein_note": "La raccolta comprende la prima edizione del 1818, l’edizione riveduta del 1831, la storica edizione Project Gutenberg e la traduzione francese in tre volumi del 1832. Il testo del 1831 è quello che i lettori conoscono oggi; l’edizione del 1818 è il romanzo come apparve per la prima volta, in forma anonima.",
        "works_lead": "Quindici titoli in ventotto volumi, dalle prime edizioni alle traduzioni francesi.",
        "essays_lead": "Contributi tra recensioni ottocentesche, studi critici e ricerca contemporanea.",
        "essays_note": "Le descrizioni riportano l’abstract originale; nella versione italiana, ove disponibile, è proposta la traduzione italiana.",
        "works_note_title": "Non scaricabili da Project Gutenberg",
        "works_note": "Il catalogo elenca due edizioni di Frankenstein senza file di testo: l’eBook 6542, ancora soggetto a copyright, e l’eBook 20038, che è un audiolibro. Sono escluse dal conteggio dei volumi.",
        "in_this_section": "In questa sezione",
    },
}


def t(lang: str, key: str) -> str:
    return UI[lang][key]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def root_for(page_path: str) -> str:
    return "../" * (len(Path(page_path).parts) - 1)


def p_path(lang: str, key: str) -> str:
    return PAGE_PATHS[key][lang]


def work_url(lang: str, wid: str) -> str:
    return f"works/{wid}/index.html" if lang == "en" else f"it/opere/{wid}/index.html"


def essay_url(lang: str, slug: str) -> str:
    return f"essays/{slug}/index.html" if lang == "en" else f"it/saggi/{slug}/index.html"


def other_lang(lang: str) -> str:
    return "it" if lang == "en" else "en"


def group_label(group: str, lang: str) -> str:
    if lang == "en":
        return ESSAY_GROUP_EN.get(group, group)
    if group == "History of a Six Weeks' Tour":
        return "History of a Six Weeks’ Tour"
    return group


def work_group_label(group: str, lang: str) -> str:
    return WORK_GROUPS_EN.get(group, group) if lang == "en" else group


def work_title(work: dict, lang: str) -> str:
    return work.get("title", "")


def work_desc(work: dict, lang: str | None = None) -> str:
    key = f"desc_{lang}" if lang else "desc"
    return work.get(key) or work.get("desc_en") or work.get("desc_it") or work.get("desc", "")


def work_year(work: dict, lang: str) -> str:
    return work.get(f"year_{lang}") or work.get("year", "")


def essay_title(essay: dict, lang: str) -> str:
    return essay.get(f"title_{lang}") or essay.get("title", "")


def essay_authors(essay: dict, lang: str) -> str:
    return essay.get(f"authors_{lang}") or essay.get("authors", "")


def essay_desc(essay: dict, lang: str) -> str:
    if lang == "it":
        base = essay.get("desc_it") or essay.get("desc_en") or essay.get("desc", "")
        return (ABSTRACT_TRANSLATIONS.get(essay.get("slug", "")) or base) if base.strip() else ""
    return essay.get("desc_en") or essay.get("desc") or essay.get("desc_it", "")


def essay_year_number(essay: dict) -> int:
    m = re.search(r"\d{4}", str(essay.get("year", "")))
    return int(m.group(0)) if m else 0


def type_label(essay: dict, lang: str) -> str:
    raw = essay.get("type", "article")
    return TYPE_LABELS[lang].get(raw, raw)


def license_label(essay: dict, lang: str) -> str:
    raw = essay.get("license", "unspecified")
    return LICENSE_LABELS[lang].get(raw, raw)


def number_words(n: int, lang: str) -> str:
    if lang == "it":
        base = {0: "zero", 1: "uno", 2: "due", 3: "tre", 4: "quattro", 5: "cinque", 6: "sei", 7: "sette", 8: "otto", 9: "nove", 10: "dieci", 11: "undici", 12: "dodici", 13: "tredici", 14: "quattordici", 15: "quindici", 16: "sedici", 17: "diciassette", 18: "diciotto", 19: "diciannove", 20: "venti", 30: "trenta", 40: "quaranta", 50: "cinquanta", 60: "sessanta", 70: "settanta", 80: "ottanta", 90: "novanta", 100: "cento", 200: "duecento", 300: "trecento", 400: "quattrocento", 500: "cinquecento", 600: "seicento", 700: "settecento", 800: "ottocento", 900: "novecento"}
        if n <= 20:
            return base[n]
        if n < 100:
            tens, rest = divmod(n, 10)
            v = base[tens * 10]
            if rest == 0:
                return v
            if rest in (1, 8):
                v = v[:-1]
            return v + base[rest]
        if n < 1000:
            hundreds, rest = divmod(n, 100)
            prefix = base[hundreds * 100]
            if rest == 0:
                return prefix
            rest_words = number_words(rest, "it")
            if hundreds == 1 and rest_words[0] == "o":
                prefix = prefix[:-1]
            return prefix + rest_words
        return str(n)
    special = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}
    if n < 20:
        return special[n]
    if n < 100:
        tens, rest = divmod(n, 10)
        return special[tens * 10] + (f"-{special[rest]}" if rest else "")
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        rest_words = number_words(rest, "en") if rest else ""
        return special[hundreds] + " hundred" + (f" and {rest_words}" if rest_words else "")
    return str(n)


def shell(lang: str, title: str, desc: str, page_path: str, active: str | None, main_html: str, other_path: str, scripts: list[str] | None = None) -> str:
    root = root_for(page_path)
    other = other_lang(lang)
    nav = [
        ("start", t(lang, "nav_start"), root + p_path(lang, "start")),
        ("works", t(lang, "nav_works"), root + p_path(lang, "works")),
        ("essays", t(lang, "nav_essays"), root + p_path(lang, "essays")),
        ("bib", t(lang, "nav_bib"), root + p_path(lang, "bib")),
    ]
    nav_parts = []
    for key, label, href in nav:
        current = ' aria-current="page"' if key == active else ""
        nav_parts.append(f'<a href="{esc(href)}"{current}>{esc(label)}</a>')
    nav_html = "".join(nav_parts)
    footer_links = [
        ("start", t(lang, "nav_start"), root + p_path(lang, "start")),
        ("works", t(lang, "nav_works"), root + p_path(lang, "works")),
        ("essays", t(lang, "nav_essays"), root + p_path(lang, "essays")),
        ("bib", t(lang, "nav_bib"), root + p_path(lang, "bib")),
        ("about", "About & method" if lang == "en" else "Il progetto e il metodo", root + p_path(lang, "about")),
    ]
    footer_ul = "".join(f'<li><a href="{esc(href)}">{esc(label)}</a></li>' for _, label, href in footer_links)
    source_items = [
        ("https://www.gutenberg.org", "Project Gutenberg"),
        ("https://archive.org", "Internet Archive"),
        ("https://en.wikisource.org", "Wikisource"),
        ("https://openalex.org", "OpenAlex"),
    ]
    sources_ul = "".join(f'<li><a href="{url}" rel="noopener">{label}</a></li>' for url, label in source_items)
    script_prefix = f'<script>window.MS_METRICS_ENDPOINT = {json.dumps(METRICS_ENDPOINT)};</script>' if METRICS_ENDPOINT else ""
    script_html = script_prefix + f'<script src="{root}metrics.js"></script>' + "".join(f'<script src="{root}{esc(s)}"></script>' for s in (scripts or []))
    canonical = abs_url(page_path)
    en_path = other_path if lang == "it" else page_path
    it_path = page_path if lang == "it" else other_path
    en_url = abs_url(en_path)
    it_url = abs_url(it_path)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="it" href="{it_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<meta property="og:site_name" content="Mary Shelley’s World">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{'it_IT' if lang == 'it' else 'en_GB'}">
<meta property="og:locale:alternate" content="{'en_GB' if lang == 'it' else 'it_IT'}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400&family=Geist:wght@400;500&family=Geist+Mono:wght@400&display=swap" rel="stylesheet">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}tokens.css?v=2">
<link rel="stylesheet" href="{root}base.css?v=2">
<link rel="stylesheet" href="{root}site.css?v=4">
</head>
<body data-root="{root}" data-lang="{lang}">
<a class="skip-link" href="#main">{esc(t(lang, 'skip'))}</a>
<header class="masthead">
  <div class="container masthead__inner">
    <a class="wordmark" href="{root}{p_path(lang, 'home')}">Mary Shelley’s World</a>
    <nav class="nav" aria-label="{esc(t(lang, 'nav_label'))}">{nav_html}<a class="nav__lang" href="{root}{esc(other_path)}" hreflang="{other}" lang="{other}">{esc(t(lang, 'lang_link'))}</a></nav>
  </div>
</header>
<main id="main">
{main_html}
</main>
<footer class="footer">
  <div class="container">
    <div class="footer__grid">
      <div>
        <a class="footer__wordmark" href="{root}{p_path(lang, 'home')}">Mary Shelley’s World</a>
        <p class="footer__line">{esc(t(lang, 'footer_line'))}</p>
      </div>
      <div>
        <h2>{esc(t(lang, 'footer_sections'))}</h2>
        <ul>{footer_ul}</ul>
      </div>
      <div>
        <h2>{esc(t(lang, 'footer_sources'))}</h2>
        <ul>{sources_ul}</ul>
      </div>
    </div>
    <p class="footer__legal">{esc(t(lang, 'footer_legal'))}</p>
  </div>
</footer>
{script_html}
</body>
</html>
"""


def write_page(page_path: str, content: str) -> None:
    path = ROOT / page_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def reader_file_links(essay: dict, lang: str, root: str, back: str = "essays", buttons: bool = False) -> str:
    file_value = essay.get("file", "")
    label = essay_title(essay, lang)
    if file_value.startswith(("http://", "https://")):
        return f'<a href="{esc(file_value)}" target="_blank" rel="noopener" aria-label="{esc(t(lang, "open_resource") + ": " + label)}">{esc(t(lang, "open_resource"))}</a>'
    ext = Path(file_value).suffix.lower().lstrip(".")
    reader_page = root + p_path(lang, "reader")
    params = {"file": file_value, "type": ext, "title": label, "back": back, "lang": lang}
    read_href = reader_page + "?" + urlencode(params, quote_via=quote)
    dl_href = root + quote(file_value, safe="/")
    read_label = {"pdf": t(lang, "read_pdf"), "epub": t(lang, "read_epub"), "txt": t(lang, "read_txt")}.get(ext, t(lang, "read"))
    dl_label = {"pdf": t(lang, "download_pdf"), "epub": t(lang, "download_epub"), "txt": t(lang, "download_txt")}.get(ext, t(lang, "download"))
    track_attrs = f' data-track="text-first-click" data-essay="{esc(essay.get("slug", ""))}"'
    read_aria = f' aria-label="{esc(read_label + ": " + label)}"'
    dl_aria = f' aria-label="{esc(dl_label + ": " + label)}"'
    if buttons:
        return (
            f'<a class="btn btn--primary" href="{esc(read_href)}"{track_attrs}{read_aria}>{esc(read_label)}</a>'
            f'<a class="btn btn--secondary" href="{esc(dl_href)}" download{dl_aria}>{esc(dl_label)}</a>'
        )
    return f'<a href="{esc(read_href)}"{track_attrs}{read_aria}>{esc(read_label)}</a><br><a href="{esc(dl_href)}" download{dl_aria}>{esc(dl_label)}</a>'


def work_files_html(work: dict, lang: str, root: str) -> str:
    tags = []
    wid = work.get("id", "")
    work_label = work_title(work, lang)
    track_attrs = f' data-track="text-first-click" data-work="{esc(wid)}"'
    for f in work.get("files", []):
        label = f.get(f"label_{lang}") or f.get("label", "")
        epub = f.get("epub", "")
        txt = f.get("txt", "")
        pg = f.get("pg", "")
        links = []
        if epub:
            params = {"file": epub, "type": "epub", "title": work_label, "back": "works", "lang": lang, "work": wid, "edition": label}
            read_href = root + p_path(lang, "reader") + "?" + urlencode(params, quote_via=quote)
            links.append(f'<a href="{esc(read_href)}"{track_attrs} aria-label="{esc(t(lang, "read_epub") + ": " + label + " — " + work_label)}">{esc(t(lang, "read_epub"))}</a>')
            links.append(f'<a href="{esc(root + quote(epub, safe="/"))}" download aria-label="{esc(t(lang, "download_epub") + ": " + label + " — " + work_label)}">{esc(t(lang, "download_epub"))}</a>')
        if txt:
            html_path = f"documenti/opere/lettura/PG{pg}.html"
            if (ROOT / html_path).exists():
                links.append(f'<a href="{esc(root + html_path)}?v=6"{track_attrs} aria-label="{esc(t(lang, "read_txt") + ": " + label + " — " + work_label)}">{esc(t(lang, "read_txt"))}</a>')
            links.append(f'<a href="{esc(root + quote(txt, safe="/"))}" download aria-label="{esc(t(lang, "download_txt") + ": " + label + " — " + work_label)}">{esc(t(lang, "download_txt"))}</a>')
        tags.append(f'<li><span class="files__label">{esc(label)}</span><span class="files__links">{" ".join(links)}</span></li>')
    return '<ul class="files">' + "".join(tags) + "</ul>"


def related_essays_for_work(work: dict) -> tuple[list[dict], list[dict]]:
    wid = work.get("id", "")
    group = WORK_ESSAY_GROUP.get(wid)
    group_items = [e for e in ESSAYS if e.get("group") == group] if group else []
    recent = sorted(group_items, key=lambda x: (essay_year_number(x), x.get("title", "")), reverse=True)[:6]
    keyword = {
        "frankenstein": "frankenstein",
        "last-man": "last man",
    }.get(wid)
    early = []
    if keyword:
        early = [
            e for e in ESSAYS
            if e.get("group") == "Recensioni e saggi ottocento" and keyword in e.get("title", "").lower()
        ]
    return early, recent


def render_work_detail(work: dict, lang: str) -> None:
    wid = work["id"]
    page_path = work_url(lang, wid)
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = work_url(other, wid)
    title = work_title(work, lang)
    desc = work_desc(work, lang)
    group = work_group_label(work.get("group", ""), lang)
    pgs = ", ".join(f.get("pg", "") for f in work.get("files", []) if f.get("pg"))
    cover_url = root + quote("assets/covers/" + work.get("cover", ""), safe="/")
    related_group = WORK_ESSAY_GROUP.get(wid)
    related_items = [e for e in ESSAYS if related_group and e.get("group") == related_group]
    related_count = len(related_items)
    years = [essay_year_number(e) for e in related_items if essay_year_number(e)]
    year_span = f"{min(years)}–{max(years)}" if years else "—"
    open_count = sum(1 for e in related_items if str(e.get("license", "")).startswith(("cc-", "public-domain", "open-access", "other-oa")))
    dossier = DOSSIERS.get(wid, {})
    dossier_intro = (dossier.get("intro") or {}).get(lang) or (
        "A curated entry point into the criticism indexed for this work." if lang == "en" else "Un punto d’ingresso curato nella critica indicizzata per quest’opera."
    )
    by_slug = {e["slug"]: e for e in ESSAYS}
    selected = [by_slug[s] for s in dossier.get("selected", []) if s in by_slug]
    if not selected and related_items:
        selected = sorted(related_items, key=lambda x: (essay_year_number(x), x.get("title", "")), reverse=True)[:4]

    selected_rows = []
    for e in selected:
        href = root + essay_url(lang, e["slug"])
        meta = " · ".join(x for x in [essay_authors(e, lang), e.get("venue", "")] if x)
        selected_rows.append(
            f'<li><span class="link-list__year">{esc(e.get("year", ""))}</span>'
            f'<span><a href="{esc(href)}">{esc(essay_title(e, lang))}</a>'
            f'<span class="link-list__meta">{esc(meta)}</span></span></li>'
        )
    selected_html = f'<ul class="link-list">{"".join(selected_rows)}</ul>' if selected_rows else f'<p class="muted">{esc(t(lang, "no_critical"))}</p>'

    all_link = ""
    if related_group and related_count:
        all_href = root + p_path(lang, "essays") + "?group=" + quote(related_group)
        all_link = f'<p class="section-note"><a href="{esc(all_href)}">{esc(t(lang, "see_all_essays"))} {esc(group_label(related_group, lang))} ({related_count}) →</a></p>'
    else:
        general_href = root + p_path(lang, "essays") + "?group=" + quote("Studi generali")
        all_link = f'<p class="section-note"><a href="{esc(general_href)}">{esc(t(lang, "all_essays_link"))} · {esc(group_label("Studi generali", lang))} →</a></p>'

    bib_link = ""
    if wid in ("frankenstein", "last-man"):
        bib_link = f'<p class="section-note"><a href="{esc(root + p_path(lang, "bib"))}">{"Bibliography and resources" if lang == "en" else "Bibliografia e risorse"} →</a></p>'

    note_html = ""
    if wid == "frankenstein":
        note_html = f'<div class="note-band"><h3>{esc(t(lang, "editions_note_title"))}</h3><p>{esc(t(lang, "frankenstein_note"))}</p></div>'

    hero_cta = ""
    first_file = next((f for f in work.get("files", []) if f.get("epub")), None)
    if first_file:
        edition_label = first_file.get(f"label_{lang}") or first_file.get("label", "")
        params = {"file": first_file["epub"], "type": "epub", "title": title, "back": "works", "lang": lang, "work": wid, "edition": edition_label}
        hero_href = root + p_path(lang, "reader") + "?" + urlencode(params, quote_via=quote)
        hero_label = f"{t(lang, 'read_epub')} — {edition_label}"
        hero_cta = (
            f'<div class="btn-row"><a class="btn btn--primary" href="{esc(hero_href)}" data-track="text-first-click" data-work="{esc(wid)}" '
            f'aria-label="{esc(hero_label + ": " + title)}">{esc(hero_label)}</a>'
            f'<a class="btn btn--secondary" href="#editions">{"Browse editions" if lang == "en" else "Sfoglia le edizioni"}</a></div>'
        )

    dossier_label = "Critical dossier" if lang == "en" else "Dossier critico"
    selected_label = "Selected essays" if lang == "en" else "Saggi selezionati"
    glance_label = "At a glance" if lang == "en" else "In sintesi"
    if related_count:
        glance_html = (
            f'<dl class="meta-list meta-list--stack">'
            f'<div><dt>{"Essays indexed" if lang == "en" else "Saggi indicizzati"}</dt><dd>{related_count}</dd></div>'
            f'<div><dt>{"Years" if lang == "en" else "Anni"}</dt><dd>{esc(year_span)}</dd></div>'
            f'<div><dt>{"Open access / public domain" if lang == "en" else "Open access / pubblico dominio"}</dt><dd>{open_count}</dd></div>'
            f'</dl>'
        )
    else:
        glance_html = f'<p class="muted">{esc(t(lang, "no_critical"))}</p>'

    main = f"""
<nav class="breadcrumb container" aria-label="{esc(t(lang, 'breadcrumb'))}">
  <a href="{root}{p_path(lang, 'works')}">{esc(t(lang, 'works'))}</a> <span aria-hidden="true">/</span> <span>{esc(title)}</span>
</nav>
<section class="detail-hero">
  <div class="container detail-hero__grid">
    <div class="detail-hero__cover"><img src="{esc(cover_url)}" alt="{esc(('Cover of ' if lang == 'en' else 'Copertina di ') + title)}" width="600" height="900"></div>
    <div>
      <p class="eyebrow">{esc(group)}</p>
      <h1>{esc(title)}</h1>
      <p class="lead">{esc(desc)}</p>
      {hero_cta}
      <dl class="meta-list">
        <div><dt>{esc(t(lang, 'years'))}</dt><dd>{esc(work_year(work, lang))}</dd></div>
        <div><dt>Project Gutenberg</dt><dd>{esc(pgs)}</dd></div>
      </dl>
      <p class="detail-back"><a href="{root}{p_path(lang, 'works')}">← {esc(t(lang, 'back_works'))}</a></p>
    </div>
  </div>
</section>
<section class="section" id="editions">
  <div class="container detail-layout">
    <div>
      <h2>{esc(t(lang, 'editions'))}</h2>
      {work_files_html(work, lang, root)}
      {note_html}
    </div>
    <aside class="detail-aside">
      <h2>{esc(glance_label)}</h2>
      {glance_html}
      {bib_link}
    </aside>
  </div>
</section>
<section class="section section--quiet dossier">
  <div class="container">
    <div class="section__head"><h2>{esc(dossier_label)}</h2></div>
    <p class="dossier-intro">{esc(dossier_intro)}</p>
    <h3>{esc(selected_label)}</h3>
    {selected_html}
    {all_link}
  </div>
</section>
"""
    html_text = shell(lang, f"{title}, Mary Shelley’s World", desc, page_path, "works", main, other_path)
    write_page(page_path, html_text)


def citation_plain(essay: dict, lang: str) -> str:
    authors = essay_authors(essay, lang)
    title = essay_title(essay, lang)
    venue = essay.get("venue", "")
    year = essay.get("year", "")
    doi = essay.get("doi", "")
    parts = [f"{authors}." if authors else "", f"“{title}.”", f"{venue}," if venue else "", f"{year}." if year else "", f"DOI: {doi}" if doi else ""]
    return " ".join(x for x in parts if x).replace(" ,", ",")


def citation_bibtex(essay: dict) -> str:
    title = essay.get("title", "")
    authors = essay.get("authors", "")
    year = str(essay.get("year", "")).replace(" ", "")
    venue = essay.get("venue", "")
    doi = essay.get("doi", "")
    first_author = re.split(r"[;,]", authors)[0].strip() if authors else "shelley"
    surname = re.sub(r"[^A-Za-z0-9]+", "", first_author.split()[-1] if first_author.split() else "author") or "author"
    first_word = re.sub(r"[^A-Za-z0-9]+", "", title.split()[0] if title.split() else "work").lower() or "work"
    key = f"{surname[:18]}{year}{first_word[:12]}"
    fields = [f"  author = {{{authors}}}", f"  title = {{{title}}}", f"  year = {{{year}}}"]
    if venue:
        fields.append(f"  journal = {{{venue}}}")
    if doi:
        fields.append(f"  doi = {{{doi}}}")
    return "@article{" + key + ",\n" + ",\n".join(fields) + "\n}"


def citation_ris(essay: dict) -> str:
    lines = ["TY  - JOUR"]
    for author in [a.strip() for a in re.split(r";", essay.get("authors", "")) if a.strip()]:
        lines.append(f"AU  - {author}")
    lines.append(f"TI  - {essay.get('title', '')}")
    if essay.get("venue"):
        lines.append(f"JO  - {essay.get('venue', '')}")
    if essay.get("year"):
        lines.append(f"PY  - {essay.get('year', '')}")
    if essay.get("doi"):
        lines.append(f"DO  - {essay.get('doi', '')}")
    if essay.get("file", "").startswith("http"):
        lines.append(f"UR  - {essay.get('file', '')}")
    lines.append("ER  -")
    return "\n".join(lines)


def render_essay_detail(essay: dict, lang: str) -> None:
    slug = essay["slug"]
    page_path = essay_url(lang, slug)
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = essay_url(other, slug)
    title = essay_title(essay, lang)
    authors = essay_authors(essay, lang)
    desc = essay_desc(essay, lang)
    other_desc = essay_desc(essay, other)
    group = essay.get("group", "")
    group_text = group_label(group, lang)

    meta_parts = []
    if essay.get("year"):
        meta_parts.append(f'<div><dt>{"Year" if lang == "en" else "Anno"}</dt><dd>{esc(essay.get("year"))}</dd></div>')
    if essay.get("venue"):
        meta_parts.append(f'<div><dt>{"Journal / venue" if lang == "en" else "Rivista / sede"}</dt><dd>{esc(essay.get("venue"))}</dd></div>')
    meta_parts.append(f'<div><dt>{"Type" if lang == "en" else "Tipo"}</dt><dd>{esc(type_label(essay, lang))}</dd></div>')
    meta_parts.append(f'<div><dt>{"Licence" if lang == "en" else "Licenza"}</dt><dd>{esc(license_label(essay, lang))}</dd></div>')
    if essay.get("doi"):
        meta_parts.append(f'<div><dt>DOI</dt><dd><a href="{esc(essay["doi"])}" rel="noopener" target="_blank">{esc(essay["doi"])}</a></dd></div>')

    abstract_extra = ""
    if desc.strip() and other_desc.strip() and desc.strip() != other_desc.strip():
        abstract_extra = f'<details class="abstract-other"><summary>{esc(t(lang, "abstract_other"))}</summary><p lang="{other}">{esc(other_desc)}</p></details>'
    elif desc.strip() and other_desc.strip() and desc.strip() == other_desc.strip():
        abstract_extra = f'<p class="page-note">{"Abstract in the original language (untranslated)." if lang == "en" else "Abstract nella lingua originale (non tradotto)."}</p>'
    if lang == "it" and slug in ABSTRACT_TRANSLATIONS:
        abstract_extra = '<p class="page-note">Traduzione italiana dell’abstract originale.</p>' + abstract_extra

    work_link = ""
    work_id = GROUP_WORK.get(group)
    if work_id:
        work = next((w for w in WORKS if w["id"] == work_id), None)
        if work:
            work_href = root + work_url(lang, work_id)
            work_link = f'<p class="section-note"><a href="{esc(work_href)}">{esc(t(lang, "work_page"))}: {esc(work_title(work, lang))} →</a></p>'

    related = [e for e in ESSAYS if e.get("group") == group and e.get("slug") != slug]
    related = sorted(related, key=lambda x: (essay_year_number(x), x.get("title", "")), reverse=True)[:4]
    related_html = ""
    if related:
        rows = []
        for e in related:
            href = root + essay_url(lang, e["slug"])
            rows.append(
                f'<li><span class="link-list__year">{esc(e.get("year", ""))}</span>'
                f'<span><a href="{esc(href)}">{esc(essay_title(e, lang))}</a>'
                f'<span class="link-list__meta">{esc(essay_authors(e, lang))}</span></span></li>'
            )
        related_html = f'<h2>{esc(t(lang, "related_essays"))}</h2><ul class="link-list">{"".join(rows)}</ul>'

    catalog_href = root + p_path(lang, "essays") + "?group=" + quote(group)
    # Escape the <pre> content and keep each citation in its own node for copy buttons.
    plain = esc(citation_plain(essay, lang))
    bibtex = esc(citation_bibtex(essay))
    ris = esc(citation_ris(essay))

    abstract_heading = t(lang, "abstract")
    abstract_note = ""
    if not desc.strip():
        abstract_note = f'<p class="page-note">{"Abstract not available in the catalogue — consult the PDF." if lang == "en" else "Abstract non disponibile nel catalogo: consulta il PDF."}</p>'
    elif desc.rstrip().endswith(("…", "...")):
        abstract_heading = "Abstract (excerpt)" if lang == "en" else "Abstract (estratto)"
        abstract_note = f'<p class="page-note">{"Excerpt only — the complete abstract is in the PDF." if lang == "en" else "Solo estratto: l’abstract completo è nel PDF."}</p>'
    copy_error = "Copy failed — select the text and copy it manually." if lang == "en" else "Copia non riuscita: seleziona il testo e copialo manualmente."

    main = f"""
<nav class="breadcrumb container" aria-label="{esc(t(lang, 'breadcrumb'))}">
  <a href="{root}{p_path(lang, 'essays')}">{esc(t(lang, 'essays'))}</a> <span aria-hidden="true">/</span> <a href="{esc(catalog_href)}">{esc(group_text)}</a> <span aria-hidden="true">/</span> <span>{esc(title)}</span>
</nav>
<article class="detail-article container" data-slug="{esc(slug)}">
  <header class="detail-head">
    <p class="eyebrow">{esc(group_text)}</p>
    <h1>{esc(title)}</h1>
    <p class="lead">{esc(authors)}</p>
    <div class="btn-row detail-actions">{reader_file_links(essay, lang, root, back="essays", buttons=True)}</div>
    <dl class="meta-list">{"".join(meta_parts)}</dl>
  </header>
  <div class="detail-layout">
    <div>
      <h2>{esc(abstract_heading)}</h2>
      <p class="abstract-text">{esc(desc) if desc.strip() else esc("—")}</p>
      {abstract_note}
      {abstract_extra}
      <div class="citation-box">
        <h2>{esc(t(lang, "how_to_cite"))}</h2>
        <pre id="citation-plain" class="citation-text">{plain}</pre>
        <div class="btn-row">
          <button type="button" class="btn btn--secondary" data-copy-target="citation-plain" data-copied="{esc(t(lang, 'copied'))}" data-copy-error="{esc(copy_error)}">{esc(t(lang, 'copy'))}</button>
        </div>
        <details class="citation-format">
          <summary>{esc(t(lang, "bibtex"))}</summary>
          <pre id="citation-bibtex" class="citation-text">{bibtex}</pre>
          <div class="btn-row"><button type="button" class="btn btn--secondary" data-copy-target="citation-bibtex" data-copied="{esc(t(lang, 'copied'))}" data-copy-error="{esc(copy_error)}">{esc(t(lang, 'copy'))} {esc(t(lang, "bibtex"))}</button></div>
        </details>
        <details class="citation-format">
          <summary>{esc(t(lang, "ris"))}</summary>
          <pre id="citation-ris" class="citation-text">{ris}</pre>
          <div class="btn-row"><button type="button" class="btn btn--secondary" data-copy-target="citation-ris" data-copied="{esc(t(lang, 'copied'))}" data-copy-error="{esc(copy_error)}">{esc(t(lang, 'copy'))} {esc(t(lang, "ris"))}</button></div>
        </details>
        <p id="copy-status" class="visually-hidden" role="status" aria-live="polite"></p>
      </div>
    </div>
    <aside class="detail-aside">
      {work_link}
      {related_html}
      <p class="section-note"><a href="{esc(catalog_href)}">{esc(t(lang, 'see_all_essays'))} {esc(group_text)} →</a></p>
    </aside>
  </div>
</article>
"""
    html_text = shell(lang, f"{title}, Mary Shelley’s World", desc[:180], page_path, "essays", main, other_path, scripts=["detail.js"])
    write_page(page_path, html_text)


def render_works_catalog(lang: str) -> None:
    page_path = p_path(lang, "works")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "works")
    groups: list[str] = []
    for w in WORKS:
        if w["group"] not in groups:
            groups.append(w["group"])
    sections = []
    for group in groups:
        entries = []
        for w in WORKS:
            if w["group"] != group:
                continue
            detail_href = root + work_url(lang, w["id"])
            cover = root + quote("assets/covers/" + w.get("cover", ""), safe="/")
            title = work_title(w, lang)
            pgs = ", ".join(f.get("pg", "") for f in w.get("files", []) if f.get("pg"))
            year_label = t(lang, "years") if lang == "en" else "Anni"
            entries.append(f"""<article class="work-entry" id="{esc(w['id'])}">
  <div class="work-entry__cover"><img src="{esc(cover)}" alt="{esc(('Cover of ' if lang == 'en' else 'Copertina di ') + title)}" loading="lazy" width="600" height="900"></div>
  <div><h3><a href="{esc(detail_href)}">{esc(title)}</a></h3><p class="work-entry__meta">{esc(year_label)}: {esc(work_year(w, lang))}<br>Project Gutenberg: {esc(pgs)}</p><p class="work-entry__desc">{esc(work_desc(w, lang))}</p><p class="work-entry__more"><a class="btn btn--secondary" href="{esc(detail_href)}" aria-label="{esc(('Editions and texts: ' if lang == 'en' else 'Edizioni e testi: ') + title)}">{esc(t(lang, 'work_details'))}</a></p></div>
</article>""")
        sections.append(f'<section class="group"><div class="container"><h2>{esc(work_group_label(group, lang))}</h2>{"".join(entries)}</div></section>')
    main = f"""
<section class="page-head"><div class="container"><h1>{esc(t(lang, 'works'))}</h1><p class="lead">{esc(t(lang, 'works_lead'))}</p></div></section>
{"".join(sections)}
<section class="group"><div class="container"><div class="note-band"><h3>{esc(t(lang, 'works_note_title'))}</h3><p>{esc(t(lang, 'works_note'))}</p></div></div></section>
"""
    write_page(page_path, shell(lang, f"{t(lang, 'works')}, Mary Shelley’s World", ("All of Mary Shelley’s freely available works, in EPUB and plain text, with a description of every edition." if lang == "en" else "Tutte le opere di Mary Shelley disponibili liberamente, in EPUB e testo, con la descrizione di ogni edizione."), page_path, "works", main, other_path))


def sorted_group_names() -> list[str]:
    present = {e.get("group", "") for e in ESSAYS}
    ordered = [g for g in ESSAY_GROUP_ORDER if g in present]
    ordered.extend(sorted(g for g in present if g and g not in ordered))
    return ordered


def render_essays_catalog(lang: str) -> None:
    page_path = p_path(lang, "essays")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "essays")
    groups = sorted_group_names()
    total = len(ESSAYS)

    def year_value(e: dict) -> str:
        return str(e.get("year", ""))

    years = sorted({year_value(e) for e in ESSAYS if year_value(e)}, key=lambda y: (-essay_year_number({"year": y}), y))
    types = sorted({e.get("type", "article") for e in ESSAYS}, key=lambda x: TYPE_LABELS[lang].get(x, x))
    licenses = sorted({e.get("license", "unspecified") for e in ESSAYS}, key=lambda x: LICENSE_LABELS[lang].get(x, x))

    group_options = "".join(
        f'<option value="{esc(g)}">{esc(group_label(g, lang))} ({sum(1 for e in ESSAYS if e.get("group") == g)})</option>' for g in groups
    )
    year_options = f'<option value="">{esc(t(lang, "all_years"))}</option>' + "".join(f'<option value="{esc(y)}">{esc(y)}</option>' for y in years)
    type_options = f'<option value="">{esc(t(lang, "all_types"))}</option>' + "".join(f'<option value="{esc(x)}">{esc(TYPE_LABELS[lang].get(x, x))}</option>' for x in types)
    license_options = f'<option value="">{esc(t(lang, "all_licenses"))}</option>' + "".join(f'<option value="{esc(x)}">{esc(LICENSE_LABELS[lang].get(x, x))}</option>' for x in licenses)

    sections = []
    for group in groups:
        items = [e for e in ESSAYS if e.get("group") == group]
        articles = []
        for e in items:
            title = essay_title(e, lang)
            authors = essay_authors(e, lang)
            desc = essay_desc(e, lang)
            detail_href = root + essay_url(lang, e["slug"])
            search_text = " ".join([
                e.get("title", ""), e.get("title_en", ""), e.get("title_it", ""),
                e.get("authors", ""), e.get("authors_en", ""), e.get("authors_it", ""),
                str(e.get("year", "")), e.get("venue", ""), e.get("desc", ""),
                e.get("desc_en", ""), e.get("desc_it", ""),
                type_label(e, lang), license_label(e, lang), group_label(group, lang),
            ]).lower()
            venue_html = f' · {esc(e.get("venue"))}' if e.get("venue") else ""
            desc_html = f'<p class="essay__desc">{esc(desc)}</p>' if desc.strip() else ''
            articles.append(f"""<article class="essay" data-slug="{esc(e["slug"])}" data-group="{esc(group)}" data-group-id="{esc(e.get('group_id', ''))}" data-year="{esc(e.get('year', ''))}" data-type="{esc(e.get('type', 'article'))}" data-license="{esc(e.get('license', 'unspecified'))}" data-search="{esc(search_text)}">
  <span class="essay__year">{esc(e.get("year", ""))}</span>
  <div><h3><a href="{esc(detail_href)}">{esc(title)}</a></h3><p class="essay__byline">{esc(authors)}{venue_html}</p>{desc_html}<p class="essay__tags"><span class="badge">{esc(type_label(e, lang))}</span><span class="badge">{esc(license_label(e, lang))}</span></p></div>
  <div class="essay__actions">{reader_file_links(e, lang, root, back="essays")}<br><a href="{esc(detail_href)}" aria-label="{esc(t(lang, 'details') + ': ' + title)}">{esc(t(lang, "details"))}</a><span class="essay__license">{esc(license_label(e, lang))}</span></div>
</article>""")
        sections.append(f'<section class="essay-group" data-group-section="{esc(group)}"><div class="container"><h2>{esc(group_label(group, lang))}</h2>{"".join(articles)}</div></section>')

    count_label = t(lang, "one_essay") if total == 1 else f"{total}{t(lang, 'many_essays')}"
    more_label = "More filters" if lang == "en" else "Altri filtri"
    reset_label = "Reset filters" if lang == "en" else "Azzera filtri"
    sorted_label = "Sorted results" if lang == "en" else "Risultati ordinati"
    empty_reset = "Show all essays" if lang == "en" else "Mostra tutti i saggi"
    fulltext_label = "Search inside the full text (~7.6 MB, loaded on demand)" if lang == "en" else "Cerca nel testo completo (~7,6 MB, caricato su richiesta)"
    if lang == "en":
        lead_text = f"{number_words(total, 'en').capitalize()} contributions: nineteenth-century reviews, critical studies and contemporary research."
        meta_text = f"{number_words(total, 'en').capitalize()} essays and critical studies on Mary Shelley and her works, in the public domain and open access."
    else:
        lead_text = f"{number_words(total, 'it').capitalize()} contributi tra recensioni ottocentesche, studi critici e ricerca contemporanea."
        meta_text = f"{number_words(total, 'it').capitalize()} saggi e studi critici su Mary Shelley e le sue opere, in pubblico dominio e accesso aperto."
    main = f"""
<section class="page-head"><div class="container"><h1>{esc(t(lang, 'essays'))}</h1><p class="lead">{esc(lead_text)}</p><p class="page-note">{esc(t(lang, 'essays_note'))}</p></div></section>
<section><div class="container"><form class="filters filters--advanced" role="search" onsubmit="return false">
  <div class="field field--wide"><label for="search">{esc(t(lang, 'search_label'))}</label><input id="search" type="search" placeholder="{esc(t(lang, 'search_placeholder'))}" autocomplete="off"></div>
  <div class="field"><label for="group">{esc(t(lang, 'filter_group'))}</label><select id="group"><option value="">{esc(t(lang, 'all_essays'))} ({total})</option>{group_options}</select></div>
  <details class="filter-disclosure" id="filter-disclosure">
    <summary>{esc(more_label)}</summary>
    <div class="filter-disclosure__grid">
      <div class="field"><label for="year">{esc(t(lang, 'filter_year'))}</label><select id="year">{year_options}</select></div>
      <div class="field"><label for="type">{esc(t(lang, 'filter_type'))}</label><select id="type">{type_options}</select></div>
      <div class="field"><label for="license">{esc(t(lang, 'filter_license'))}</label><select id="license">{license_options}</select></div>
      <div class="field field--check"><label class="check"><input id="fulltext" type="checkbox"> {esc(fulltext_label)}</label><span id="fulltext-status" class="field-hint" aria-live="polite"></span></div>
    </div>
  </details>
  <div class="field field--sort"><label for="sort">{esc(t(lang, 'sort'))}</label><select id="sort"><option value="">{esc(t(lang, 'sort_catalog'))}</option><option value="year-desc">{esc(t(lang, 'sort_year_desc'))}</option><option value="year-asc">{esc(t(lang, 'sort_year_asc'))}</option><option value="title">{esc(t(lang, 'sort_title'))}</option></select></div>
  <div class="list-toolbar"><p class="essay-count" id="essay-count" aria-live="polite">{esc(count_label)}</p><button type="button" class="btn btn--secondary btn--small" id="reset-filters">{esc(reset_label)}</button></div>
  <div id="active-filters" class="active-filters" aria-live="polite"></div>
</form></div></section>
<section id="sorted-results" hidden><div class="container"><h2 id="sorted-heading">{esc(sorted_label)}</h2><div id="sorted-list"></div></div></section>
{"".join(sections)}
<div class="container list-footer">
  <button type="button" class="btn btn--secondary" id="load-more" hidden></button>
  <div class="empty-state" id="empty-state" hidden><p>{esc(t(lang, "no_results"))}</p><button type="button" class="btn btn--secondary" id="empty-reset">{esc(empty_reset)}</button></div>
</div>
"""
    write_page(page_path, shell(lang, f"{t(lang, 'essays')}, Mary Shelley’s World", meta_text, page_path, "essays", main, other_path, scripts=["app.js?v=3"]))


PATHS_DATA = {
    "en": [
        {"title": "Frankenstein: the book and the myth", "text": "Start with the 1818 edition, compare it with 1831, then read the reviews and criticism that made the creature a modern myth.", "links": [("Read Frankenstein", "work:frankenstein"), ("Reviews and criticism", "group:Frankenstein")]},
        {"title": "The Last Man: the end of the world", "text": "Mary Shelley’s apocalyptic novel about plague, politics and grief — and the criticism that has rediscovered it.", "links": [("Read The Last Man", "work:last-man"), ("Criticism on The Last Man", "group:The Last Man")]},
        {"title": "Mary Shelley beyond Frankenstein", "text": "Historical fiction, domestic novels, travel writing and the experiments that followed her most famous book.", "links": [("Valperga", "work:valperga"), ("Lodore", "work:lodore"), ("Rambles in Germany and Italy", "work:rambles")]},
        {"title": "Mary Shelley as editor and biographer", "text": "Her editions of Percy Shelley’s poems and her lives of Italian, Spanish, Portuguese and French writers show another face of her authorship.", "links": [("Notes to the Poems", "work:notes"), ("Lives of Italy, Spain and Portugal", "work:lives-italy")]},
    ],
    "it": [
        {"title": "Frankenstein: il libro e il mito", "text": "Inizia dall’edizione del 1818, confrontala con quella del 1831, poi leggi le recensioni e la critica che hanno reso la creatura un mito moderno.", "links": [("Leggi Frankenstein", "work:frankenstein"), ("Recensioni e critica", "group:Frankenstein")]},
        {"title": "The Last Man: la fine del mondo", "text": "Il romanzo apocalittico di Mary Shelley tra peste, politica e lutto — e la critica che lo ha riscoperto.", "links": [("Leggi The Last Man", "work:last-man"), ("Critica su The Last Man", "group:The Last Man")]},
        {"title": "Mary Shelley oltre Frankenstein", "text": "Romanzo storico, romanzo domestico, scrittura di viaggio e gli esperimenti che seguono il libro più celebre.", "links": [("Valperga", "work:valperga"), ("Lodore", "work:lodore"), ("Rambles in Germany and Italy", "work:rambles")]},
        {"title": "Mary Shelley curatrice e biografa", "text": "Le sue edizioni delle poesie di Percy Shelley e le vite di letterati italiani, spagnoli, portoghesi e francesi mostrano un’altra faccia della sua scrittura.", "links": [("Notes to the Poems", "work:notes"), ("Lives of Italy, Spain and Portugal", "work:lives-italy")]},
    ],
}

THEMES = {
    "en": [
        ("Creation and responsibility", "What do we owe the things we make — creatures, children, books, technologies?"),
        ("Nature and science", "From the sublime Alps to the laboratory: knowledge, ambition and their limits."),
        ("Politics and history", "Republics, tyranny and the names of power, from Lucca to post-Napoleonic Europe."),
        ("Grief and memory", "Loss, widowhood and the act of writing as a way of keeping the dead close."),
        ("Women, family, education", "Daughters, mothers, wives and the question of what a woman may learn and become."),
        ("Italy and travel", "The places, landscapes and cities that shaped her imagination and her books."),
    ],
    "it": [
        ("Creazione e responsabilità", "Che cosa dobbiamo alle cose che creiamo — creature, figli, libri, tecnologie?"),
        ("Natura e scienza", "Dalle Alpi sublimi al laboratorio: conoscenza, ambizione e i loro limiti."),
        ("Politica e storia", "Repubbliche, tirannidi e i nomi del potere, da Lucca all’Europa post-napoleonica."),
        ("Lutto e memoria", "Perdita, vedovanza e la scrittura come modo di tenere vicino chi non c’è più."),
        ("Donne, famiglia, educazione", "Figlie, madri, mogli e la domanda su cosa una donna possa imparare e diventare."),
        ("Italia e viaggio", "I luoghi, i paesaggi e le città che hanno formato il suo immaginario e i suoi libri."),
    ],
}

BIO_SHORT = {
    "en": [
        "Mary Wollstonecraft Shelley (1797–1851) was born in London, the daughter of the philosopher William Godwin and the writer and feminist Mary Wollstonecraft. She grew up among books, radical ideas and the writers of her parents’ circle.",
        "In 1816, at Lake Geneva with Percy Bysshe Shelley and Lord Byron, she began Frankenstein, published anonymously in 1818. After Percy’s death in 1822 she returned to England and supported herself and her son by writing novels, biographies, travel books and editions of her husband’s poetry.",
    ],
    "it": [
        "Mary Wollstonecraft Shelley (1797–1851) nacque a Londra, figlia del filosofo William Godwin e della scrittrice femminista Mary Wollstonecraft. Crebbe tra libri, idee radicali e gli scrittori della cerchia dei genitori.",
        "Nel 1816, sul lago di Ginevra con Percy Bysshe Shelley e Lord Byron, iniziò Frankenstein, pubblicato in forma anonima nel 1818. Dopo la morte di Percy nel 1822 tornò in Inghilterra e mantenne sé e il figlio scrivendo romanzi, biografie, libri di viaggio e edizioni delle poesie del marito.",
    ],
}

BIO_LONG = {
    "en": [
        "Mary Wollstonecraft Godwin was born on 30 August 1797 in London. Her mother, Mary Wollstonecraft, died ten days after the birth; her father, William Godwin, raised her in a household of writers, publishers and radical political ideas. She was educated largely at home and read widely in literature, history and philosophy.",
        "In 1814 she left England with Percy Bysshe Shelley. The couple travelled through France, Switzerland, Germany and Holland, and in 1816 spent the summer at Lake Geneva with Lord Byron, John Polidori and Claire Clairmont. It was there that Mary began Frankenstein; or, The Modern Prometheus, published anonymously in 1818 and revised in 1831.",
        "The years in Italy (1818–1822) were intense and traumatic: the deaths of two children, the birth of Percy Florence, and Percy Shelley’s drowning in the Gulf of Spezia in July 1822. Returning to England, Mary Shelley wrote the historical novel Valperga (1823), the apocalyptic The Last Man (1826), Perkin Warbeck (1830), Lodore (1835) and Falkner (1837); she also edited Percy’s poems and wrote biographical and critical lives for Dionysius Lardner’s Cabinet Cyclopaedia and travel books such as Rambles in Germany and Italy (1844).",
        "She died in London on 1 February 1851. Her work is now read not only as Gothic fiction but as political, historical and biographical writing by one of the most original authors of the Romantic age.",
    ],
    "it": [
        "Mary Wollstonecraft Godwin nacque il 30 agosto 1797 a Londra. La madre, Mary Wollstonecraft, morì dieci giorni dopo il parto; il padre, William Godwin, la crebbe in una casa di scrittori, editori e idee politiche radicali. Si formò soprattutto a casa e lesse molto di letteratura, storia e filosofia.",
        "Nel 1814 lasciò l’Inghilterra con Percy Bysshe Shelley. I due attraversarono Francia, Svizzera, Germania e Olanda e nel 1816 passarono l’estate sul lago di Ginevra con Lord Byron, John Polidori e Claire Clairmont. Fu lì che Mary iniziò Frankenstein; or, The Modern Prometheus, pubblicato anonimo nel 1818 e rivisto nel 1831.",
        "Gli anni italiani (1818–1822) furono intensi e traumatici: la morte di due figli, la nascita di Percy Florence e l’annegamento di Percy Shelley nel golfo di La Spezia nel luglio 1822. Tornata in Inghilterra, Mary Shelley scrisse il romanzo storico Valperga (1823), l’apocalittico The Last Man (1826), Perkin Warbeck (1830), Lodore (1835) e Falkner (1837); curò inoltre le poesie di Percy e scrisse vite biografiche e critiche per la Cabinet Cyclopaedia di Dionysius Lardner e libri di viaggio come Rambles in Germany and Italy (1844).",
        "Morì a Londra il 1º febbraio 1851. La sua opera è oggi letta non solo come narrativa gotica ma come scrittura politica, storica e biografica di una delle autrici più originali dell’età romantica.",
    ],
}

TIMELINE = {
    "en": [
        ("1797", "Born in London on 30 August, daughter of William Godwin and Mary Wollstonecraft."),
        ("1814", "Leaves England with Percy Bysshe Shelley; travels through France and Switzerland."),
        ("1816", "At Lake Geneva begins Frankenstein; travels to Italy the following year."),
        ("1818", "Frankenstein is published anonymously; the Shelleys move to Italy."),
        ("1822", "Percy Bysshe Shelley drowns in the Gulf of Spezia; Mary returns to England."),
        ("1823", "Publishes Valperga, her first historical novel."),
        ("1826", "Publishes The Last Man, a novel of plague and the end of humanity."),
        ("1831", "Publishes the revised edition of Frankenstein with a new introduction."),
        ("1835–1839", "Writes lives of Italian, Spanish, Portuguese and French writers for Lardner’s Cabinet Cyclopaedia."),
        ("1837", "Publishes Falkner, her last novel published in her lifetime."),
        ("1844", "Publishes Rambles in Germany and Italy."),
        ("1851", "Dies in London on 1 February."),
    ],
    "it": [
        ("1797", "Nasce a Londra il 30 agosto, figlia di William Godwin e Mary Wollstonecraft."),
        ("1814", "Lascia l’Inghilterra con Percy Bysshe Shelley; viaggia in Francia e Svizzera."),
        ("1816", "Sul lago di Ginevra inizia Frankenstein; l’anno seguente raggiunge l’Italia."),
        ("1818", "Frankenstein esce anonimo; gli Shelley si stabiliscono in Italia."),
        ("1822", "Percy Bysshe Shelley annega nel golfo di La Spezia; Mary torna in Inghilterra."),
        ("1823", "Pubblica Valperga, il suo primo romanzo storico."),
        ("1826", "Pubblica The Last Man, romanzo di peste e fine dell’umanità."),
        ("1831", "Pubblica l’edizione riveduta di Frankenstein con una nuova introduzione."),
        ("1835–1839", "Scrive le vite di letterati italiani, spagnoli, portoghesi e francesi per la Cabinet Cyclopaedia di Lardner."),
        ("1837", "Pubblica Falkner, ultimo romanzo uscito in vita."),
        ("1844", "Pubblica Rambles in Germany and Italy."),
        ("1851", "Muore a Londra il 1º febbraio."),
    ],
}

PEOPLE_PLACES = {
    "en": [
        ("People", "Mary Wollstonecraft, William Godwin, Percy Bysshe Shelley, Lord Byron, Claire Clairmont, John Polidori, Leigh Hunt, Thomas Love Peacock."),
        ("Places", "London; Lake Geneva; Venice, Naples, Rome and Pisa; the Gulf of Spezia; Italy and the Alps."),
        ("Books to begin with", "Frankenstein (1818 and 1831), The Last Man, Valperga, Lodore, Mathilda."),
    ],
    "it": [
        ("Persone", "Mary Wollstonecraft, William Godwin, Percy Bysshe Shelley, Lord Byron, Claire Clairmont, John Polidori, Leigh Hunt, Thomas Love Peacock."),
        ("Luoghi", "Londra; il lago di Ginevra; Venezia, Napoli, Roma e Pisa; il golfo di La Spezia; l’Italia e le Alpi."),
        ("Libri da cui iniziare", "Frankenstein (1818 e 1831), The Last Man, Valperga, Lodore, Mathilda."),
    ],
}


def resolve_path_spec(spec: str, lang: str, root: str) -> str:
    kind, value = spec.split(":", 1)
    if kind == "work":
        return root + work_url(lang, value)
    if kind == "group":
        return root + p_path(lang, "essays") + "?group=" + quote(value)
    if kind == "page":
        return root + p_path(lang, value)
    return "#"


def render_paths(lang: str, root: str, detailed: bool = False, limit: int | None = None) -> str:
    cards = []
    items = READING_PATHS[:limit] if limit else READING_PATHS
    for item in items:
        pid = item.get("id", "")
        title = (item.get("title") or {}).get(lang, "")
        text = (item.get("text") or {}).get(lang, "")
        links = "".join(
            f'<a class="path-card__link" href="{esc(resolve_path_spec(link["to"], lang, root))}" data-track="path-click" data-path="{esc(pid)}">{esc((link.get("label") or {}).get(lang, ""))}</a>'
            for link in item.get("links", [])
        )
        cards.append(f'<article class="path-card" data-path-id="{esc(pid)}"><h3>{esc(title)}</h3><p>{esc(text)}</p><div class="path-card__links">{links}</div></article>')
    return f'<div class="path-grid{" path-grid--detailed" if detailed else ""}">{"".join(cards)}</div>'


def render_home(lang: str) -> None:
    page_path = p_path(lang, "home")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "home")
    total = len(ESSAYS)
    lead = ("Twenty-eight volumes, " + number_words(total, "en") + " essays, one writer.") if lang == "en" else ("Ventotto volumi, " + number_words(total, "it") + " saggi, una sola scrittrice.")
    featured_ids = ["frankenstein", "last-man", "valperga", "lodore"]
    work_cards = []
    for wid in featured_ids:
        w = next((x for x in WORKS if x["id"] == wid), None)
        if not w:
            continue
        href = root + work_url(lang, wid)
        cover = root + quote("assets/covers/" + w.get("cover", ""), safe="/")
        work_cards.append(f'<a class="work-card" href="{esc(href)}"><div class="work-card__cover"><img src="{esc(cover)}" alt="{esc(("Cover of " if lang == "en" else "Copertina di ") + work_title(w, lang))}" loading="lazy" width="600" height="900"></div><h3>{esc(work_title(w, lang))}</h3><p class="work-card__meta">{esc(work_year(w, lang))}</p></a>')

    def find(pred):
        return next((e for e in ESSAYS if pred(e)), None)

    picks = []
    candidates = [
        lambda e: e.get("year") == "1818" and e.get("group") == "Recensioni e saggi ottocento",
        lambda e: "remarks on frankenstein" in e.get("title", "").lower(),
        lambda e: e.get("year") == "1826" and e.get("group") == "Recensioni e saggi ottocento" and "last man" in e.get("title", "").lower(),
        lambda e: e.get("title", "").strip() == "Mrs. Shelley" and e.get("year") == "1890",
        lambda e: "die romane und novellen" in e.get("title", "").lower(),
        lambda e: e.get("group") == "Valperga" and e.get("year") == "2026",
    ]
    for pred in candidates:
        e = find(pred)
        if e and e not in picks:
            picks.append(e)
    for e in ESSAYS:
        if len(picks) >= 6:
            break
        if e not in picks:
            picks.append(e)
    essay_rows = []
    for e in picks[:6]:
        href = root + essay_url(lang, e["slug"])
        essay_rows.append(f'<a class="index__row" href="{esc(href)}"><span class="index__year">{esc(e.get("year", ""))}</span><div><h3>{esc(essay_title(e, lang))}</h3><span class="index__meta">{esc(essay_authors(e, lang))}</span></div><span class="index__tag">{esc(group_label(e.get("group", ""), lang))}</span></a>')

    doors = f"""
<section class="section doors">
  <div class="container">
    <div class="section__head"><h2>{'Two ways in' if lang == 'en' else 'Due modi per entrare'}</h2></div>
    <div class="doors__grid">
      <article class="door">
        <p class="eyebrow">{'For the curious reader' if lang == 'en' else 'Per il lettore curioso'}</p>
        <h3>{'Start reading' if lang == 'en' else 'Inizia a leggere'}</h3>
        <p>{'A short biography, themes, reading paths and the books to begin with — without assuming you already know the criticism.' if lang == 'en' else 'Una biografia breve, i temi, percorsi di lettura e i libri da cui iniziare — senza dare per scontato che tu conosca già la critica.'}</p>
        <p class="door__links"><a href="{root}{p_path(lang, 'start')}">{esc(t(lang, 'start'))}</a> · <a href="{root}{p_path(lang, 'mary')}">Mary Shelley</a></p>
      </article>
      <article class="door">
        <p class="eyebrow">{'For study and research' if lang == 'en' else 'Per lo studio e la ricerca'}</p>
        <h3>{'Research library' if lang == 'en' else 'Biblioteca di ricerca'}</h3>
        <p>{'Every text, every essay, metadata, DOI, licences and the complete bibliography — built for searching, reading and citing.' if lang == 'en' else 'Tutti i testi, tutti i saggi, metadati, DOI, licenze e la bibliografia completa — pensata per cercare, leggere e citare.'}</p>
        <p class="door__links"><a href="{root}{p_path(lang, 'works')}">{esc(t(lang, 'works'))}</a> · <a href="{root}{p_path(lang, 'essays')}">{esc(t(lang, 'essays'))}</a></p>
      </article>
    </div>
  </div>
</section>
"""
    bio_teaser = f"""
<section class="section section--quiet">
  <div class="container bio-teaser">
    <div>
      <p class="eyebrow">{'Mary Shelley' if lang == 'en' else 'Mary Shelley'}</p>
      <h2>{'The woman behind the books' if lang == 'en' else 'La donna dietro i libri'}</h2>
    </div>
    <div>
      <p>{esc(BIO_SHORT[lang][0])}</p>
      <p class="section-note"><a href="{root}{p_path(lang, 'mary')}">{'Read the biography and timeline' if lang == 'en' else 'Leggi biografia e cronologia'} →</a></p>
    </div>
  </div>
</section>
"""

    main = f"""
<section class="hero">
  <div class="container hero__grid">
    <div class="hero__text">
      <h1 class="hero__title">Mary Shelley’s World</h1>
      <p class="hero__lead">{esc(lead)}</p>
      <div class="hero__actions">
        <a class="btn btn--primary" href="{root}{p_path(lang, 'start')}">{esc(t(lang, 'start'))}</a>
        <a class="btn btn--secondary" href="{root}{p_path(lang, 'works')}">{'Browse the works' if lang == 'en' else 'Sfoglia le opere'}</a>
      </div>
    </div>
    <figure class="hero__figure">
      <span class="plate"><img src="{root}assets/covers/PG41445.jpg" alt="{'Front cover of the 1818 Project Gutenberg edition of Frankenstein; or, The Modern Prometheus' if lang == 'en' else 'Copertina dell’edizione Project Gutenberg 1818 di Frankenstein; or, The Modern Prometheus'}" width="600" height="900" fetchpriority="high"></span>
      <figcaption>{'Frankenstein, 1818 edition. Cover of the Project Gutenberg eBook 41445.' if lang == 'en' else 'Frankenstein, edizione 1818. Copertina dell’edizione Project Gutenberg, eBook 41445.'}</figcaption>
    </figure>
  </div>
</section>
{doors}
<section class="section" id="paths">
  <div class="container">
    <div class="section__head"><h2>{'Where to begin' if lang == 'en' else 'Da dove iniziare'}</h2></div>
    {render_paths(lang, root, limit=4)}
  </div>
</section>
<section class="section" id="opere">
  <div class="container">
    <div class="section__head"><h2>{esc(t(lang, 'works'))}</h2><a class="section__link" href="{root}{p_path(lang, 'works')}">{esc(t(lang, 'all_works'))}</a></div>
    <div class="work-grid">{"".join(work_cards)}</div>
  </div>
</section>
<section class="section" id="saggi">
  <div class="container">
    <div class="section__head"><h2>{esc(t(lang, 'essays'))}</h2><a class="section__link" href="{root}{p_path(lang, 'essays')}">{esc(t(lang, 'all_essays_link'))}</a></div>
    <div class="index">{"".join(essay_rows)}</div>
  </div>
</section>
{bio_teaser}
<section class="band" id="bibliografia">
  <div class="container band__grid">
    <div class="band__text"><h2>{'The complete bibliography' if lang == 'en' else 'La bibliografia completa'}</h2><p>{'First editions, translations, stories, poems and critical writings, as ordered by Wikipedia.' if lang == 'en' else 'Le prime edizioni, le traduzioni, i racconti, le poesie e gli scritti critici, come li ordina Wikipedia.'}</p></div>
    <div class="band__action"><a class="btn btn--secondary" href="{root}{p_path(lang, 'bib')}">{'Open the bibliography' if lang == 'en' else 'Apri la bibliografia'}</a></div>
  </div>
</section>
"""
    write_page(page_path, shell(lang, "Mary Shelley’s World, works and essays" if lang == "en" else "Mary Shelley’s World, opere e saggi", "A digital library of Mary Shelley’s works and of the criticism that has accompanied them." if lang == "en" else "Una biblioteca digitale delle opere di Mary Shelley e della critica che le ha accompagnate.", page_path, None, main, other_path))


def render_start(lang: str) -> None:
    page_path = p_path(lang, "start")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "start")
    bio_html = "".join(f"<p>{esc(x)}</p>" for x in BIO_SHORT[lang])
    theme_links = ["work:frankenstein", "group:Frankenstein", "work:valperga", "work:mathilda", "work:mathilda", "work:sixweeks"]
    themes_html = "".join(
        f'<a class="theme-card" href="{esc(resolve_path_spec(theme_links[i], lang, root))}"><h3>{esc(a)}</h3><p>{esc(b)}</p></a>'
        for i, (a, b) in enumerate(THEMES[lang])
    )
    editions = t(lang, "frankenstein_note")
    frankenstein_href = root + work_url(lang, "frankenstein")
    editions_title = "The editions of Frankenstein" if lang == "en" else "Le edizioni di Frankenstein"
    main = f"""
<section class="page-head"><div class="container"><h1>{'Start here' if lang == 'en' else 'Inizia da qui'}</h1><p class="lead">{'A guided way into Mary Shelley’s world: who she was, what to read first, and how to follow the threads.' if lang == 'en' else 'Una porta d’ingresso guidata nel mondo di Mary Shelley: chi era, cosa leggere per primo e come seguire i fili.'}</p></div></section>
<section class="section">
  <div class="container prose-wide">
    <h2>{'Mary Shelley in five minutes' if lang == 'en' else 'Mary Shelley in cinque minuti'}</h2>
    {bio_html}
    <p class="section-note"><a href="{root}{p_path(lang, 'mary')}">{'Biography, timeline and key places' if lang == 'en' else 'Biografia, cronologia e luoghi chiave'} →</a></p>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="section__head"><h2>{'Reading paths' if lang == 'en' else 'Percorsi di lettura'}</h2></div>
    {render_paths(lang, root, detailed=True)}
  </div>
</section>
<section class="section">
  <div class="container prose-wide">
    <h2>{esc(editions_title)}</h2>
    <p>{esc(editions)}</p>
    <p class="section-note"><a href="{esc(frankenstein_href)}">{'Open the Frankenstein page' if lang == 'en' else 'Apri la pagina di Frankenstein'} →</a></p>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="section__head"><h2>{'Themes' if lang == 'en' else 'Temi'}</h2></div>
    <div class="theme-grid">{themes_html}</div>
  </div>
</section>
<section class="band">
  <div class="container band__grid">
    <div class="band__text"><h2>{'Ready to read?' if lang == 'en' else 'Pronto a leggere?'}</h2><p>{'All texts are free to read in the browser and to download as EPUB or plain text.' if lang == 'en' else 'Tutti i testi sono liberamente leggibili nel browser e scaricabili in EPUB o testo semplice.'}</p></div>
    <div class="band__action"><a class="btn btn--secondary" href="{root}{p_path(lang, 'works')}">{esc(t(lang, 'all_works'))}</a></div>
  </div>
</section>
"""
    write_page(page_path, shell(lang, f"{'Start here' if lang == 'en' else 'Inizia da qui'}, Mary Shelley’s World", "A guided introduction to Mary Shelley, her life and her works." if lang == "en" else "Un’introduzione guidata a Mary Shelley, la sua vita e le sue opere.", page_path, "start", main, other_path))


def render_mary(lang: str) -> None:
    page_path = p_path(lang, "mary")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "mary")
    bio_html = "".join(f"<p>{esc(x)}</p>" for x in BIO_LONG[lang])
    timeline_html = "".join(f'<li><span class="timeline__year">{esc(y)}</span><span>{esc(text)}</span></li>' for y, text in TIMELINE[lang])
    people_html = "".join(f'<div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>' for title, text in PEOPLE_PLACES[lang])
    main = f"""
<section class="page-head"><div class="container"><h1>Mary Shelley</h1><p class="lead">1797–1851 · {'Novelist, editor, biographer and travel writer' if lang == 'en' else 'Romanziera, curatrice, biografa e scrittrice di viaggio'}</p></div></section>
<section class="section">
  <div class="container prose-wide">{bio_html}</div>
</section>
<section class="section">
  <div class="container">
    <div class="section__head"><h2>{'Timeline' if lang == 'en' else 'Cronologia'}</h2></div>
    <ul class="timeline">{timeline_html}</ul>
  </div>
</section>
<section class="section">
  <div class="container people-grid">{people_html}</div>
</section>
<section class="band">
  <div class="container band__grid">
    <div class="band__text"><h2>{'Her works' if lang == 'en' else 'Le sue opere'}</h2><p>{'Fifteen titles in twenty-eight volumes, with critical resources and related essays.' if lang == 'en' else 'Quindici titoli in ventotto volumi, con risorse critiche e saggi correlati.'}</p></div>
    <div class="band__action"><a class="btn btn--secondary" href="{root}{p_path(lang, 'works')}">{esc(t(lang, 'all_works'))}</a></div>
  </div>
</section>
"""
    write_page(page_path, shell(lang, f"Mary Shelley, Mary Shelley’s World", "Mary Shelley: biography, timeline, people and places." if lang == "en" else "Mary Shelley: biografia, cronologia, persone e luoghi.", page_path, "start", main, other_path))


def render_about(lang: str) -> None:
    page_path = p_path(lang, "about")
    root = root_for(page_path)
    other = other_lang(lang)
    other_path = p_path(other, "about")
    total = len(ESSAYS)
    volumes = sum(len(w.get("files", [])) for w in WORKS)
    if lang == "en":
        title = "About and method"
        lead = "What Mary Shelley’s World is, where its texts come from, how the catalogue is built, and how the site handles metrics and privacy."
        sections = f"""
<section class="section">
  <div class="container prose-wide">
    <h2>What this site is</h2>
    <p>Mary Shelley’s World is a bilingual digital library of Mary Shelley’s works and of the criticism that has accompanied them. It is designed for two kinds of readers: the curious reader who wants a guided way in, and the student or researcher who needs texts, editions, metadata and citations.</p>
    <p>All documents are stored locally in the repository: no external API is required to read them. The site is static and can be served by any web server or static host.</p>
    <h2>The catalogue</h2>
    <p>The library currently contains {len(WORKS)} work entries in {volumes} volumes, {total} catalogue essays and reviews, a full bibliography adapted from Wikipedia, and EPUB, plain-text and PDF readers. Essays are listed with authors, year, venue, type, licence, DOI where available and a dedicated page.</p>
    <h2>Sources</h2>
    <p>Primary texts come from Project Gutenberg; essays and reviews come from public-domain archives, open-access journals and repositories; bibliographic data are checked against OpenAlex, Wikisource, the Internet Archive and Wikipedia. Every source and licence is recorded in the catalogue and manifests.</p>
    <h2>How sources are checked</h2>
    <p>Each text is stored locally and linked from a work or essay record. Records are checked for missing files, duplicate entries, clear licences and consistent metadata before the pages are published; the catalogue is regenerated whenever new material is added. Full-text search covers the local PDF, EPUB and TXT files.</p>
    <h2>Licences and reuse</h2>
    <p>The site code is released under the MIT licence. Project Gutenberg texts remain under their Project Gutenberg licence; public-domain texts are free of copyright; open-access essays keep the licence recorded for each item (for example CC BY, CC BY-SA or CC BY-NC); the Wikipedia bibliography is CC BY-SA 4.0. The licence for every essay is shown on its page and recorded in the catalogue manifest.</p>
    <h2>How to cite the site</h2>
    <pre class="citation-text">Mary Shelley’s World: works, essays and bibliography. 2026. Available at {SITE_URL}/ (accessed {date_label(lang)}).</pre>
    <p>Each essay page includes citation tools (plain text, BibTeX and RIS) and the reader context offers a quick citation for the text being read.</p>
    <h2>Metrics and privacy</h2>
    <p>The site does not use cookies, advertising or third-party tracking. A small optional instrumentation script records anonymous interaction events only when a metrics endpoint is configured by the site owner: first click on a text, path clicks, searches with no results, and citation copies. Without an endpoint, events remain local and are not transmitted anywhere.</p>
    <p class="section-note"><a href="{root}{p_path(lang, 'start')}">Start here</a> · <a href="{root}{p_path(lang, 'works')}">Works</a> · <a href="{root}{p_path(lang, 'essays')}">Essays</a> · <a href="{root}{p_path(lang, 'bib')}">Bibliography</a></p>
  </div>
</section>
"""
    else:
        title = "Il progetto e il metodo"
        lead = "Che cos’è Mary Shelley’s World, da dove vengono i testi, come è costruito il catalogo e come il sito gestisce metriche e privacy."
        sections = f"""
<section class="section">
  <div class="container prose-wide">
    <h2>Che cos’è questo sito</h2>
    <p>Mary Shelley’s World è una biblioteca digitale bilingue delle opere di Mary Shelley e della critica che le ha accompagnate. È pensata per due tipi di lettori: chi si avvicina con curiosità e desidera un percorso guidato, e chi studia o fa ricerca e ha bisogno di testi, edizioni, metadati e citazioni.</p>
    <p>Tutti i documenti sono conservati localmente nel repository: per leggerli non serve alcuna API esterna. Il sito è statico e può essere servito da qualsiasi web server o hosting statico.</p>
    <h2>Il catalogo</h2>
    <p>La biblioteca contiene attualmente {len(WORKS)} opere in {volumes} volumi, {total} voci di catalogo tra saggi e recensioni, una bibliografia completa adattata da Wikipedia e lettori per EPUB, testo semplice e PDF. Ogni saggio è indicizzato con autori, anno, sede, tipo, licenza, DOI quando disponibile e una pagina dedicata.</p>
    <h2>Fonti</h2>
    <p>I testi principali provengono da Project Gutenberg; saggi e recensioni da archivi di pubblico dominio, riviste open access e repository; i dati bibliografici sono verificati su OpenAlex, Wikisource, Internet Archive e Wikipedia. Ogni fonte e licenza è registrata nel catalogo e nei manifest.</p>
    <h2>Come vengono verificate le fonti</h2>
    <p>Ogni testo è conservato localmente e collegato a una scheda opera o saggio. Prima della pubblicazione le schede vengono controllate per file mancanti, duplicati, licenze chiare e metadati coerenti; il catalogo viene rigenerato quando arrivano nuovi materiali. La ricerca nel testo completo copre i PDF, gli EPUB e i TXT locali.</p>
    <h2>Licenze e riuso</h2>
    <p>Il codice del sito è rilasciato con licenza MIT. I testi di Project Gutenberg restano sotto la licenza di Project Gutenberg; i testi di pubblico dominio sono liberi da copyright; gli articoli open access mantengono la licenza registrata per ciascuna voce (per esempio CC BY, CC BY-SA o CC BY-NC); la bibliografia da Wikipedia è CC BY-SA 4.0. La licenza di ogni saggio è indicata nella sua pagina e registrata nel manifest del catalogo.</p>
    <h2>Come citare il sito</h2>
    <pre class="citation-text">Mary Shelley’s World: opere, saggi e bibliografia. 2026. Disponibile su {SITE_URL}/ (accesso in data {date_label(lang)}).</pre>
    <p>Ogni pagina saggio include strumenti di citazione (testo semplice, BibTeX e RIS) e il contesto del lettore offre una citazione rapida per il testo in lettura.</p>
    <h2>Metriche e privacy</h2>
    <p>Il sito non usa cookie, pubblicità né tracciamento di terze parti. Un piccolo script di strumentazione opzionale registra eventi anonimi solo se il gestore del sito configura un endpoint: primo click su un testo, click sui percorsi, ricerche senza risultati e copia di citazioni. Senza endpoint gli eventi restano locali e non vengono trasmessi.</p>
    <p class="section-note"><a href="{root}{p_path(lang, 'start')}">Inizia da qui</a> · <a href="{root}{p_path(lang, 'works')}">Opere</a> · <a href="{root}{p_path(lang, 'essays')}">Saggi</a> · <a href="{root}{p_path(lang, 'bib')}">Bibliografia</a></p>
  </div>
</section>
"""
    main = f"""
<section class="page-head"><div class="container"><h1>{esc(title)}</h1><p class="lead">{esc(lead)}</p></div></section>
{sections}
"""
    write_page(page_path, shell(lang, f"{title}, Mary Shelley’s World", lead, page_path, None, main, other_path))


def date_label(lang: str) -> str:
    return "18 December 2026" if lang == "en" else "18 dicembre 2026"


def restore_file(path: str, prefix: str = "") -> str | None:
    """Resolve a local path that differs only by straight/curly apostrophes."""
    raw = path
    if prefix and raw.startswith(prefix):
        raw = raw[len(prefix):]
    if (ROOT / raw).exists():
        return path if not prefix else prefix + raw
    target = ROOT / raw
    folder = target.parent
    if not folder.is_dir():
        return None
    wanted = target.name.replace("’", "'").replace("‘", "'")
    for candidate in sorted(folder.iterdir()):
        if candidate.is_file() and candidate.name.replace("’", "'").replace("‘", "'") == wanted:
            rel = candidate.relative_to(ROOT).as_posix()
            return (prefix + rel) if prefix else rel
    return None


def clean_bibliography() -> None:
    """Phase 0 cleanup of the two bibliography pages."""
    work_pages = {
        "Valperga": "PG63337",
        "Perkin Warbeck": "PG66749",
        "Lodore": "PG64555",
        "Falkner": "PG64329",
        "Rambles in Germany and Italy": "PG74280",
        "History of a Six Weeks' Tour": "PG52790",
    }
    for rel, lang in [("bibliography.html", "en"), ("it/bibliografia.html", "it")]:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        root = root_for(rel)
        # Remove scraping artifacts.
        text = text.replace("<h2>-</h2>\n", "")
        text = text.replace("<h2>-</h2>", "")
        text = re.sub(r" \.</li>", ".</li>", text)
        # Fix the related-works table links using works.json.
        prefix = "documenti/opere/lettura/"
        for label, pg in work_pages.items():
            def fix_row(match, pg=pg):
                row = match.group(0)
                return re.sub(rf'href="(?:\.\./)?{re.escape(prefix)}PG\d+\.html"', lambda m: 'href="' + ("../" if m.group(0).startswith('href="../') else "") + prefix + pg + '.html"', row)
            text = re.sub(rf"<tr>(?:(?!</tr>).)*?<td>{re.escape(label)}</td>(?:(?!</tr>).)*?</tr>", fix_row, text, flags=re.S)
        # Rewrite legacy reader links: correct target page, resolve file paths,
        # and encode query parameters safely.
        target = "lettore.html" if lang == "it" else "reader.html"

        def fix_reader_href(match):
            from urllib.parse import parse_qs
            raw_href = match.group(1)
            parsed = urlsplit(raw_href)
            qs = parse_qs(parsed.query)
            params = {}
            for key in ("file", "type", "title", "back", "lang"):
                if key in qs and qs[key]:
                    params[key] = qs[key][0]
            if "file" in params and not params["file"].startswith(("http://", "https://")):
                old_file = params["file"]
                # Try the path as-is, then with typographic apostrophes restored.
                fixed = old_file
                if not (ROOT / fixed).exists():
                    resolved = restore_file(old_file)
                    if resolved:
                        fixed = resolved
                params["file"] = fixed
            if "lang" not in params:
                params["lang"] = lang
            return 'href="' + target + "?" + urlencode(params, quote_via=quote) + '"'

        text = re.sub(r'href="((?:\.\./)?(?:reader|lettore)\.html\?[^"]+)"', fix_reader_href, text)
        # Fix any local download links whose filename differs only by apostrophes.
        def fix_download_href(match):
            href = match.group(1)
            parsed = urlsplit(href)
            path = unquote(parsed.path)
            if not path or path.startswith(("http://", "https://")):
                return match.group(0)
            candidate = (ROOT / path.lstrip("/")) if path.startswith("/") else (ROOT / rel).parent / path
            if not candidate.exists():
                resolved = restore_file(path, prefix=root_for(rel))
                if resolved:
                    return 'href="' + quote(resolved, safe="/") + '"'
            return match.group(0)

        text = re.sub(r'href="([^"]*documenti/[^"]+)"', fix_download_href, text)
        # Translate the curated sections on the English page.
        if lang == "en":
            head, sep, tail = text.partition("<h2>Frankenstein: critica, edizioni e risorse</h2>")
            if sep:
                tail = sep + tail
                replacements = {
                    "<h2>Frankenstein: critica, edizioni e risorse</h2>": "<h2>Frankenstein: criticism, editions and resources</h2>",
                    "<h2>The Last Man: critica, edizioni e risorse</h2>": "<h2>The Last Man: criticism, editions and resources</h2>",
                    "<h3>Edizioni critiche e annotate</h3>": "<h3>Critical and annotated editions</h3>",
                    "<h3>Saggi critici fondamentali (public domain / open access)</h3>": "<h3>Key critical essays (public domain / open access)</h3>",
                    "<h3>Recensioni e studi ottocento (public domain)</h3>": "<h3>Nineteenth-century reviews and studies (public domain)</h3>",
                    "<h3>Opere correlate e contesto (Project Gutenberg / public domain)</h3>": "<h3>Related works and context (Project Gutenberg / public domain)</h3>",
                    "<h3>Studi knarf / Victorian Web (public domain)</h3>": "<h3>knarf / Victorian Web studies (public domain)</h3>",
                    "<th>Tipo</th>": "<th>Type</th>",
                    "<p>Questa sezione raccoglie le principali risorse critiche, edizioni annotate e studi open access dedicati a <em>Frankenstein; or, The Modern Prometheus</em> (1818/1831), organizzati per tipologia.</p>": "<p>This section gathers the main critical resources, annotated editions and open-access studies on <em>Frankenstein; or, The Modern Prometheus</em> (1818/1831), organised by type.</p>",
                    "<p>Questa sezione raccoglie le principali risorse critiche, edizioni annotate e studi open access dedicati a <em>The Last Man</em> (1826), il romanzo apocalittico di Mary Shelley, organizzati per tipologia.</p>": "<p>This section gathers the main critical resources, annotated editions and open-access studies on <em>The Last Man</em> (1826), Mary Shelley’s apocalyptic novel, organised by type.</p>",
                    "<th>Titolo</th>": "<th>Title</th>",
                    "<th>Curatori / Autori</th>": "<th>Editors / Authors</th>",
                    "<th>Anno</th>": "<th>Year</th>",
                    "<th>Editore / Piattaforma</th>": "<th>Publisher / Platform</th>",
                    "<th>Accesso</th>": "<th>Access</th>",
                    "<th>Autore</th>": "<th>Author</th>",
                    "<th>Pubblicazione originale</th>": "<th>Original publication</th>",
                    "<th>Formato</th>": "<th>Format</th>",
                    ">Leggi online<": ">Read online<",
                }
                for a, b in replacements.items():
                    tail = tail.replace(a, b)
                text = head + tail
            # Idempotent pass for strings that may remain after the first translation.
            for a, b in {
                "<h3>Recensioni e studi ottocenteschi (public domain)</h3>": "<h3>Nineteenth-century reviews and studies (public domain)</h3>",
                "<th>Tipo</th>": "<th>Type</th>",
                "<th>Fonte</th>": "<th>Source</th>",
                ">Leggi online<": ">Read online<",
            }.items():
                text = text.replace(a, b)
        text = re.sub(r"\.\.</li>", ".</li>", text)
        # Add a jump index to the bibliography sections (idempotent).
        if 'class="biblio-toc"' not in text:
            start = text.find('<section class="biblio">')
            end = text.find('<p class="biblio__source">', start) if start >= 0 else -1
            if start >= 0 and end > start:
                chunk = text[start:end]
                headings = list(re.finditer(r"<h2>(.*?)</h2>", chunk, flags=re.S))
                toc_entries = []
                for idx, match in enumerate(headings):
                    raw = re.sub(r"<[^>]+>", "", match.group(1))
                    raw = html.unescape(raw).strip()
                    anchor = "section-" + re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
                    chunk = chunk.replace(match.group(0), f'<h2 id="{anchor}">{match.group(1)}</h2>', 1)
                    toc_entries.append((anchor, raw))
                if toc_entries:
                    toc_label = "Contents" if lang == "en" else "Indice"
                    toc_html = f'<nav class="biblio-toc" aria-label="{toc_label}"><p class="biblio-toc__label">{toc_label}</p><ul>' + "".join(
                        f'<li><a href="#{a}">{esc(label)}</a></li>' for a, label in toc_entries
                    ) + '</ul></nav>\n'
                    marker = '<div class="container">'
                    pos = chunk.find(marker)
                    if pos >= 0:
                        chunk = chunk[:pos + len(marker)] + "\n" + toc_html + chunk[pos + len(marker):]
                    text = text[:start] + chunk + text[end:]
        # Update nav + footer start link, preserving the rest of the page.
        active = "bib"
        nav = f'<nav class="nav" aria-label="{esc(t(lang, "nav_label"))}"><a href="{root}{p_path(lang, "start")}">{esc(t(lang, "nav_start"))}</a><a href="{root}{p_path(lang, "works")}">{esc(t(lang, "nav_works"))}</a><a href="{root}{p_path(lang, "essays")}">{esc(t(lang, "nav_essays"))}</a><a href="{root}{p_path(lang, "bib")}" aria-current="page">{esc(t(lang, "nav_bib"))}</a><a class="nav__lang" href="{root}{p_path("en" if lang == "it" else "it", "bib")}" hreflang="{other_lang(lang)}" lang="{other_lang(lang)}">{esc(t(lang, "lang_link"))}</a></nav>'
        text = re.sub(r'<nav class="nav"[^>]*>.*?</nav>', nav, text, count=1, flags=re.S)
        if lang == "en":
            if 'href="about/index.html"' not in text:
                text = text.replace('<li><a href="works.html">Works</a></li>', '<li><a href="about/index.html">About &amp; method</a></li>\n          <li><a href="works.html">Works</a></li>')
            if 'href="start/index.html"' not in text:
                text = text.replace('<li><a href="works.html">Works</a></li>', '<li><a href="start/index.html">Start here</a></li>\n          <li><a href="works.html">Works</a></li>')
        else:
            if 'href="metodo/index.html"' not in text:
                text = text.replace('<li><a href="opere.html">Le opere</a></li>', '<li><a href="metodo/index.html">Il progetto e il metodo</a></li>\n          <li><a href="opere.html">Le opere</a></li>')
            if 'href="inizia/index.html"' not in text:
                text = text.replace('<li><a href="opere.html">Le opere</a></li>', '<li><a href="inizia/index.html">Inizia da qui</a></li>\n          <li><a href="opere.html">Le opere</a></li>')
        extra = ""
        if 'favicon.svg' not in text:
            extra += f'<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">\n'
        if 'rel="canonical"' not in text:
            en_url = abs_url("bibliography.html")
            it_url = abs_url("it/bibliografia.html")
            extra += f'<link rel="canonical" href="{abs_url(rel)}">\n<link rel="alternate" hreflang="en" href="{en_url}">\n<link rel="alternate" hreflang="it" href="{it_url}">\n<link rel="alternate" hreflang="x-default" href="{en_url}">\n'
        if extra:
            text = text.replace('</head>', extra + '</head>')
        if '<script src="metrics.js"></script>' not in text and f'<script src="{root}metrics.js"></script>' not in text:
            text = text.replace('</body>', f'<script src="{root}metrics.js"></script>\n</body>')
        path.write_text(text, encoding="utf-8")


def validate_site() -> list[str]:
    errors: list[str] = []
    # Data validation.
    work_ids = {w["id"] for w in WORKS}
    if len(work_ids) != len(WORKS):
        errors.append("duplicate work ids")
    for w in WORKS:
        for f in w.get("files", []):
            for key in ("epub", "txt"):
                if f.get(key) and not (ROOT / f[key]).exists():
                    errors.append(f"work {w['id']}: missing {f[key]}")
            pg = f.get("pg", "")
            if pg and not (ROOT / f"documenti/opere/lettura/PG{pg}.html").exists():
                errors.append(f"work {w['id']}: missing reading page PG{pg}.html")
    if len({e.get("slug") for e in ESSAYS}) != len(ESSAYS):
        errors.append("essay slugs are not unique")
    for e in ESSAYS:
        f = e.get("file", "")
        if f.startswith(("http://", "https://")):
            continue
        if not f or not (ROOT / f).exists():
            errors.append(f"essay {e.get('slug')}: missing file {f}")
    if not (ROOT / "data" / "fulltext.json.gz").is_file():
        errors.append("missing data/fulltext.json.gz (run tools/build_fulltext.py)")
    essay_slugs = {e.get("slug") for e in ESSAYS}
    essay_groups = {e.get("group") for e in ESSAYS}
    for path_item in READING_PATHS:
        if not path_item.get("id") or not path_item.get("title", {}).get("en") or not path_item.get("title", {}).get("it"):
            errors.append(f"reading path malformed: {path_item.get('id')}")
        for link in path_item.get("links", []):
            spec = link.get("to", "")
            if ":" not in spec:
                errors.append(f"reading path {path_item.get('id')}: bad link {spec}")
                continue
            kind, value = spec.split(":", 1)
            if kind == "work" and value not in work_ids:
                errors.append(f"reading path {path_item.get('id')}: unknown work {value}")
            elif kind == "group" and value not in essay_groups:
                errors.append(f"reading path {path_item.get('id')}: unknown group {value}")
            elif kind == "page" and value not in PAGE_PATHS:
                errors.append(f"reading path {path_item.get('id')}: unknown page {value}")
    for wid, dossier in DOSSIERS.items():
        if wid not in work_ids:
            errors.append(f"dossier for unknown work {wid}")
        for slug in dossier.get("selected", []):
            if slug not in essay_slugs:
                errors.append(f"dossier {wid}: unknown essay slug {slug}")

    # Link validation over all HTML pages.
    from html.parser import HTMLParser

    class LinkParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links: list[str] = []

        def handle_starttag(self, tag, attrs):
            if tag in ("a", "img", "link", "script"):
                d = dict(attrs)
                for k in ("href", "src"):
                    if d.get(k):
                        self.links.append(d[k])

    for html_file in sorted(ROOT.rglob("*.html")):
        if ".git" in html_file.parts or "documenti" in html_file.parts:
            continue
        parser = LinkParser()
        parser.feed(html_file.read_text(encoding="utf-8"))
        for link in parser.links:
            if link.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:", "#")):
                continue
            parsed = urlsplit(link)
            if parsed.query:
                from urllib.parse import parse_qs
                qs = parse_qs(parsed.query)
                if "file" in qs:
                    target = unquote(qs["file"][0])
                    if not target.startswith(("http://", "https://")) and not (ROOT / target).exists():
                        errors.append(f"{html_file.relative_to(ROOT)}: missing reader file {target}")
            path = unquote(parsed.path)
            if not path:
                continue
            if path.startswith("/"):
                candidate = ROOT / path.lstrip("/")
            else:
                candidate = html_file.parent / path
            if not candidate.exists():
                errors.append(f"{html_file.relative_to(ROOT)}: broken link {link}")
    return errors


def main() -> int:
    for lang in ("en", "it"):
        render_home(lang)
        render_start(lang)
        render_mary(lang)
        render_about(lang)
        render_works_catalog(lang)
        render_essays_catalog(lang)
        for w in WORKS:
            render_work_detail(w, lang)
        for e in ESSAYS:
            render_essay_detail(e, lang)
    clean_bibliography()
    errors = validate_site()
    print(f"built {len(WORKS)} work pages x2 languages and {len(ESSAYS)} essay pages x2 languages")
    if errors:
        print(f"VALIDATION ERRORS ({len(errors)}):")
        for err in errors[:80]:
            print(" -", err)
        if len(errors) > 80:
            print(f" ... and {len(errors) - 80} more")
        return 1
    print("validation: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
