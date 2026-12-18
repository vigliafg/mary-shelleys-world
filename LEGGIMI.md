# Mary Shelley's World

Biblioteca digitale bilingue delle opere di Mary Wollstonecraft Shelley e della
critica che le ha accompagnate. L'inglese è la lingua predefinita; la versione
italiana completa è nella cartella `it/`.

## Pagine

| Inglese | Italiano | Contenuto |
| --- | --- | --- |
| `index.html` | `it/index.html` | Apertura con due ingressi: leggere e ricercare |
| `start/index.html` | `it/inizia/index.html` | Inizia da qui: biografia breve, percorsi, temi |
| `mary-shelley/index.html` | `it/mary-shelley/index.html` | Mary Shelley: biografia, cronologia, persone e luoghi |
| `works.html` | `it/opere.html` | Le opere, 28 volumi |
| `works/<id>/index.html` | `it/opere/<id>/index.html` | Pagine opera: edizioni, testi, risorse critiche |
| `essays.html` | `it/saggi.html` | I 232 saggi, con filtri avanzati |
| `essays/<slug>/index.html` | `it/saggi/<slug>/index.html` | Pagine saggio: abstract, metadati, DOI, licenza, citazione |
| `bibliography.html` | `it/bibliografia.html` | Bibliografia completa |
| `about/index.html` | `it/metodo/index.html` | Progetto, fonti, licenze, metriche e privacy |
| `reader.html` | `it/lettore.html` | Lettore EPUB / TXT / PDF |

Il cambio lingua è nella navigazione di ogni pagina. Nei lettori la barra dei
controlli resta fissa in alto mentre il testo scorre.

## Lettura dei documenti

- **EPUB**: il lettore estrae capitoli e immagini dall'EPUB, mostra l'indice
  (TOC, sia EPUB3 sia NCX), permette di saltare a capitoli e sezioni e ha i
  controlli per aumentare o ridurre il testo (A− / A+).
- **TXT**: ogni testo ha una pagina HTML statica generata dal file, con scorrimento
  nativo della pagina, rendering progressivo dei paragrafi e controlli A− / A+;
  funziona anche da `file://`.
- **PDF**: lettore PDF.js con pagina precedente/successiva, zoom −/+, percentuale
  e “Adatta alla larghezza”.

Il lettore EPUB richiede HTTP (server locale o Cloudflare Pages). Il lettore TXT
e il PDF funzionano anche aprendo i file con `file://`: per il TXT il browser usa
in quel caso un visualizzatore di testo di riserva.

## Documenti

- `documenti/opere/` — 28 EPUB e 28 TXT da Project Gutenberg
- `documenti/saggi/` — 232 voci di catalogo (pubblico dominio e accesso aperto)
- `documenti/metadata/` — 30 record RDF di Project Gutenberg
- `documenti/wikipedia/` — bibliografia in Markdown e wikitext
- `documenti/saggi/manifest-completo.csv` — metadati, DOI, licenze, SHA-256
- `documenti/saggi/SHA256SUMS` — checksum dei PDF

## Rigenerare il sito

```bash
python3 tools/normalize_data.py
python3 tools/build_fulltext.py
python3 tools/build_site.py
python3 tools/polish_reading_pages.py
```

`tools/build_site.py` rigenera le pagine da `data/*.json` e verifica che i file, i link locali, i percorsi di lettura e i dossier critici siano validi. La ricerca full-text usa `data/fulltext.json.gz` (indice compresso dei PDF/EPUB/TXT locali, con fallback OCR per i PDF scansionati e cache in `data/ocr/`) e si attiva dal catalogo saggi. Le traduzioni italiane degli abstract sono in `data/abstract_translations_it.json` (per slug); `tools/translate_abstracts.py` completa le voci mancanti ed è rieseguibile. I testi prodotti sono bozze da revisionare editorialmente. I percorsi sono in `data/paths.json`, le selezioni critiche per opera in `data/dossiers.json`. `metrics.js` registra eventi anonimi solo se viene configurato `window.MS_METRICS_ENDPOINT`; nessun cookie o tracker di terze parti. Schema eventi e report suggeriti in `METRICS.md`.

## Fonti

- Project Gutenberg, mirror PGLAF: <https://gutenberg.pglaf.org>
- Internet Archive: <https://archive.org>
- Wikisource: <https://en.wikisource.org>
- OpenAlex: <https://openalex.org>
- Wikipedia, *Mary Shelley bibliography*: <https://en.wikipedia.org/wiki/Mary_Shelley_bibliography>

## Licenze

Il codice del sito è MIT (vedi `LICENSE`). I testi di pubblico dominio sono
liberi da copyright; gli articoli open access conservano la licenza indicata nel
manifest. La bibliografia Wikipedia è CC BY-SA 4.0. Dettagli in
`CONTENT-LICENSES.md`.

Aggiornato il 18 dicembre 2026.
