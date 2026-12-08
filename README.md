# Mary Shelley's World

A bilingual digital library of Mary Shelley's works and of the criticism that has
accompanied them. English is the default language; the complete Italian version
lives under `it/`.

## What is here

- **15 works in 28 volumes**, from Project Gutenberg, in EPUB and plain text.
- **153 essays and reviews**, in the public domain or open access.
- **In-browser readers** for EPUB, TXT and PDF files, with a table of contents for EPUB, font-size controls, PDF zoom controls and a fixed reader toolbar. TXT files open as static HTML reading pages, split into paragraph chunks for fast scrolling; they work also from `file://`.
- **A complete bibliography** from Wikipedia's *Mary Shelley bibliography*.
- Descriptions, covers, manifests, checksums and RDF metadata.

All documents are local to this repository: no external API is required to read
them.

## Pages

| English | Italian | Content |
| --- | --- | --- |
| `index.html` | `it/index.html` | Home |
| `works.html` | `it/opere.html` | The works, 28 volumes |
| `essays.html` | `it/saggi.html` | The 153 essays, searchable |
| `bibliography.html` | `it/bibliografia.html` | Full bibliography |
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

1. Create an empty public GitHub repository and push this folder to it.
2. In Cloudflare Pages, choose **Connect to Git** and select the repository.
3. Framework preset: **None**.
4. Build command: leave empty.
5. Build output directory: `/` (the repository root).
6. Deploy.

All files are below Cloudflare Pages' 25 MiB per-file limit; the largest is
about 16 MB. The repository has well under 20,000 files.

## Structure

```
.
├── index.html, works.html, essays.html, bibliography.html, reader.html
├── it/                         Italian pages
├── assets/
│   ├── covers/                 28 covers extracted from the EPUBs
│   ├── vendor/jszip.min.js     EPUB reader dependency
│   └── vendor/pdfjs/           PDF.js viewer
├── documenti/
│   ├── opere/                  28 EPUB + 28 TXT
│   ├── saggi/                  153 PDF + manifests + checksums
│   ├── metadata/               30 RDF records
│   └── wikipedia/              bibliography source
├── data/                       works.json, essays.json
├── tokens.css, base.css, site.css, reader.css
└── app.js, reader.js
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
