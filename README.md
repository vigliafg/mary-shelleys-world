# Mary Shelley's World

A bilingual digital library of Mary Shelley's works and of the criticism that has
accompanied them. English is the default language; the complete Italian version
lives under `it/`.

## What is here

- **15 works in 28 volumes**, from Project Gutenberg, in EPUB and plain text.
- **232 essays and reviews**, in the public domain or open access (catalogue deduplicated).
- **Full-text search** over the local PDF/EPUB/TXT files, enabled on demand from the essays catalogue, with highlighted snippets.
- **Critical dossiers** for each work, reading paths, citation export (plain text, BibTeX, RIS) and a method page.
- **In-browser readers** for EPUB, TXT and PDF files, with a table of contents for EPUB, font-size controls, PDF zoom controls and a fixed reader toolbar. TXT files open as static HTML reading pages, split into paragraph chunks for fast scrolling; they work also from `file://`.
- **A complete bibliography** from Wikipedia's *Mary Shelley bibliography*.
- Descriptions, covers, manifests, checksums and RDF metadata.

All documents are local to this repository: no external API is required to read
them.

## Pages

| English | Italian | Content |
| --- | --- | --- |
| `index.html` | `it/index.html` | Home with two entry paths: read and research |
| `start/index.html` | `it/inizia/index.html` | Start here: biography in brief, reading paths, themes |
| `mary-shelley/index.html` | `it/mary-shelley/index.html` | Mary Shelley: biography, timeline, people and places |
| `works.html` | `it/opere.html` | The works, 28 volumes |
| `works/<id>/index.html` | `it/opere/<id>/index.html` | Work pages: editions, texts, critical resources |
| `essays.html` | `it/saggi.html` | The 232 essays, with advanced filters |
| `essays/<slug>/index.html` | `it/saggi/<slug>/index.html` | Essay pages: abstract, metadata, DOI, licence, citation |
| `bibliography.html` | `it/bibliografia.html` | Full bibliography |
| `about/index.html` | `it/metodo/index.html` | About, sources, licences, metrics and privacy |
| `reader.html` | `it/lettore.html` | EPUB / TXT / PDF reader |

The language switch is in the top navigation on every page.

## Run locally

The site is static. To preview it with every reader working (the EPUB reader
needs HTTP, not `file://`):

```bash
cd "Mary Shelley's World"
python3 -m http.server 8099
```

Then open <http://localhost:8099/>.

## Deploy on Cloudflare Pages

The site is live at **<https://mary-shelleys-world.pages.dev/>**.

Direct upload deployment (from the repository root):

```bash
SITE_URL=https://mary-shelleys-world.pages.dev python3 tools/build_site.py
SITE_URL=https://mary-shelleys-world.pages.dev python3 tools/build_sitemap.py
npx wrangler pages deploy . --project-name mary-shelleys-world --branch main
```

The repository is also ready for Cloudflare Pages **Connect to Git**:
framework preset **None**, empty build command, output directory `/`.

The metrics collector is a Cloudflare Worker with an Analytics Engine dataset:

```bash
cd cloudflare/metrics-worker
npx wrangler deploy
```

Its endpoint is set by `METRICS_ENDPOINT` during `build_site.py` (default:
`https://mary-shelleys-world-metrics.vigliafg.workers.dev/collect`).

All files are below Cloudflare Pages' 25 MiB per-file limit; the largest is
about 15 MB. The repository has well under 20,000 files.

## Build from data

The catalogue pages and the work/essay detail pages are generated from the JSON files:

```bash
python3 tools/normalize_data.py   # normalize and deduplicate essays.json
python3 tools/build_fulltext.py   # rebuild data/fulltext.json.gz from local documents (OCR fallback for scans)
python3 tools/build_site.py       # regenerate pages and validate local links
python3 tools/polish_reading_pages.py  # clean static text pages and add favicon
```

`tools/build_site.py` also validates that every referenced document exists, that reading paths and dossier slugs resolve, and that local links work. `data/paths.json` contains the reading paths and `data/dossiers.json` the curated critical selections for each work.

## Metrics

`metrics.js` exposes `window.msTrack(name, props)` and records anonymous events (text first click, path click, search with no results, citation copy). No cookies or third-party tracking are used; events are only transmitted if `window.MS_METRICS_ENDPOINT` is set before the script runs. See [METRICS.md](METRICS.md) for the event schema and suggested reports.

`tools/build_fulltext.py` uses `pdftotext` for normal PDFs and falls back to `pdftoppm` + `tesseract` for scanned PDFs, caching OCR text in `data/ocr/`.

Italian abstract translations live in `data/abstract_translations_it.json` (keyed by essay slug). `tools/translate_abstracts.py` fills missing entries automatically and is resumable; review the drafts before treating them as final editorial translations. New essays can be added to the map without touching `essays.json`.

When the production domain is known, generate the sitemap with:

```bash
SITE_URL=https://your-domain.example python3 tools/build_sitemap.py
```

## Structure

```
.
├── index.html, works.html, essays.html, bibliography.html, reader.html
├── start/, mary-shelley/, about/  Reading, biography and method pages
├── works/<id>/, essays/<slug>/ Generated detail pages
├── it/                         Italian pages
├── tools/                      Data normalization and static site generator
├── assets/
│   ├── covers/                 28 covers extracted from the EPUBs
│   ├── vendor/jszip.min.js     EPUB reader dependency
│   └── vendor/pdfjs/           PDF.js viewer
├── documenti/
│   ├── opere/                  28 EPUB + 28 TXT
│   ├── saggi/                  essays (PDF and EPUB) + manifests + checksums
│   ├── metadata/               30 RDF records
│   └── wikipedia/              bibliography source
├── data/                       works.json, essays.json, paths.json, dossiers.json, fulltext.json.gz, ocr/
├── tokens.css, base.css, site.css, reader.css
└── app.js, reader.js, detail.js, metrics.js
```

## Sources

- Project Gutenberg, PGLAF mirror: <https://gutenberg.pglaf.org>
- Internet Archive: <https://archive.org>
- Wikisource: <https://en.wikisource.org>
- OpenAlex: <https://openalex.org>
- Wikipedia, *Mary Shelley bibliography*: <https://en.wikipedia.org/wiki/Mary_Shelley_bibliography>

## Licensing

- **Code** (`app.js`, `reader.js`, CSS, HTML): MIT, see `LICENSE`.
- **Project Gutenberg texts**: public domain in the United States, distributed
  under the Project Gutenberg License; keep each file's header.
- **Essays**: public domain or open access; the licence for every item is in
  `documenti/saggi/manifest-completo.csv`.
- **Wikipedia bibliography**: CC BY-SA 4.0.
- **Covers**: from the Project Gutenberg editions.

See `CONTENT-LICENSES.md` for details.
