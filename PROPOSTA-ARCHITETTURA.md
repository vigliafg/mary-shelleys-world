# Proposta di architettura dell’informazione — Mary Shelley’s World

## 1. Tesi

Il sito deve diventare **un’unica biblioteca con due ingressi espliciti**:

- **Leggere / Scoprire** — per il lettore occasionale innamorato di Mary Shelley, di Frankenstein e della sua epoca.
- **Ricercare / Studiare** — per lo studioso, lo studente e chi cerca testi, edizioni, critica e metadati.

Non due siti separati, non due design diversi: **stesso corpus, stessa estetica editoriale, due percorsi di orientamento**. La home deve dire subito “da qui puoi leggere” e “da qui puoi ricercare”, senza trasformarsi in una dashboard.

Principi:

1. **Il testo al centro.** L’apparenza da biblioteca d’autore va mantenuta: carta/ink, Bodoni, copertine originali, respiro, poche decorazioni.
2. **Un solo corpus, una sola fonte di verità.** I dati vivono in JSON e le pagine sono generate da lì.
3. **Doppia velocità, non doppio pubblico ghettizzato.** Il lettore occasionale non deve sentirsi escluso dalla critica; l’accademico non deve passare da contenuti divulgativi per arrivare ai metadati.
4. **Orientamento prima di tutto.** Chi arriva deve capire in 5 secondi: che cosa c’è, da dove iniziare, come cercare.
5. **Bilinguismo reale.** IT ed EN alla pari, con etichette chiare per i contenuti non tradotti.

---

## 2. Architettura proposta

```text
/                         Home bilingue (EN default, /it/)
├── /start/               «Inizia da qui» — percorsi, biografia breve, timeline, temi
├── /mary-shelley/        Profilo, cronologia, persone, luoghi, edizioni (opzionale, può stare in /start/)
├── /works/               Catalogo delle opere
│   └── /works/<id>/      Pagina opera (descrizione, edizioni, testi, risorse correlate)
├── /essays/              Catalogo critico con ricerca e filtri
│   └── /essays/<id>/     Pagina saggio (abstract, metadati, DOI, licenza, citazione)
├── /bibliography/        Bibliografia distinta in: opere di Mary Shelley / studi e risorse
├── /reader/              Lettore EPUB / TXT / PDF (invariato nella sostanza)
└── /about/               Metodo, fonti, licenze, aggiornamenti, come citare
```

Versione italiana speculare: `/it/...`.

### Navigazione principale

Header sobrio, quattro voci + lingua:

| EN | IT |
|---|---|
| **Start here** | **Inizia da qui** |
| **Works** | **Opere** |
| **Essays** | **Saggi** |
| **Bibliography** | **Bibliografia** |
| About nel footer | Chi siamo / Metodo nel footer |

`Start here` è la porta del lettore occasionale; `Works` e `Essays` sono il cuore della biblioteca; `Bibliography` è il reference per lo studioso. L’header resta fermo su una sola riga, senza mega-menu.

---

## 3. Home: da pagina-catalogo a porta d’ingresso

La home attuale mostra subito conteggi, 4 opere e 6 saggi: è elegante ma non orienta. Proposta:

1. **Hero editoriale** — titolo, frase breve, copertina 1818 (già ottimo). Sotto, due gruppi di azioni:
   - **Inizia a leggere** → `/start/` (o `/it/inizia.html`)
   - **Esplora le opere** → `/works/`
   - link secondario: **Cerca nella critica** → `/essays/`
2. **«Da dove iniziare»** — 3 percorsi in evidenza:
   - *Frankenstein: il libro e il mito* (1818/1831, recensioni 1818, critica)
   - *The Last Man: la fine del mondo* (romanzo, critica, risorse)
   - *Mary Shelley oltre Frankenstein* (Valperga, Lodore, Falkner, viaggi, curatela)
3. **Le opere** — griglia con le 4 opere attuali, ma con etichette editoriali (“Romanzo”, “Prima edizione 1818”, “Da leggere se…”).
4. **La critica** — non 6 righe che linkano tutte alla stessa pagina, ma 3–4 saggi reali con link diretto alla pagina saggio.
5. **Una riga di contesto** — chi era Mary Shelley, una frase, link a `/mary-shelley/`.
6. **Bibliografia** — banda attuale, con precisazione “Catalogo delle opere e degli studi”.

Perché funziona: il lettore occasionale trova subito un percorso; lo studioso trova in un clic il catalogo e la ricerca.

---

## 4. `/start/` — la porta del lettore occasionale

Pagina nuova, editoriale, non accademica. Contenuti:

- **Mary Shelley in 5 minuti**: biografia breve (300–500 parole), cronologia essenziale (1797–1851), persone e luoghi.
- **Da dove iniziare**: percorsi di lettura con durata/consiglio:
  - *Se hai letto solo Frankenstein*
  - *Se vuoi capire il primo Ottocento*
  - *Se ti interessa la fine del mondo / la fantascienza*
  - *Se vuoi scoprire i romanzi dimenticati*
  - *Se ti interessa Mary editrice e biografa*
- **Le edizioni spiegate**: differenze 1818/1831, perché esistono più versioni Gutenberg.
- **Temi**: natura, creazione, solitudine, politica, famiglia, Italia.
- **Citazioni / prime righe** selezionate (con indicazione della fonte).

Nessun contenuto inventato: solo testi presenti nel corpus o biografia documentata e citabile. Le citazioni dalle opere sono già nel corpus.

---

## 5. `/works/` e pagina opera

### Catalogo `/works/`

- Filtro rapido per genere (Romanzi, Viaggi, Teatro, Racconti, Curatele).
- Indicatori editoriali: **“Inizia da qui”**, **“Edizione storica”**, **“Testo raro”**.
- Ogni scheda: copertina, titolo, anno, una frase di orientamento, azioni principali (`Leggi`, `Dettagli`).
- Indice interno/jump per genere (oggi la pagina è molto lunga).

### Pagina opera `/works/<id>/`

Oggi tutto è compresso in `works.html`; una pagina dedicata permette di:

- descrizione IT/EN (già presente in `works.json`);
- elenco edizioni/volumi con `Leggi EPUB`, `Testo`, `Scarica`;
- **nota sulle edizioni** (es. 1818 vs 1831);
- **risorse critiche correlate**: recensioni ottocentesche + saggi contemporanei filtrati per `group_id`;
- **come citare** questa edizione/volume;
- link a “Leggi” e “Scarica” senza perdere il contesto.

Questo risolve anche il problema del lettore occasionale e dello studioso: la scheda opera diventa un piccolo dossier, non una riga di catalogo.

---

## 6. `/essays/` e pagina saggio

### Catalogo `/essays/`

Mantenere ricerca e filtro per gruppo, aggiungendo:

- filtri: **anno**, **tipo** (recensione / saggio / volume / edizione critica / biografia), **lingua**, **licenza**, **rivista/venue**, **opera collegata**;
- ordinamento: anno ↑/↓, autore, titolo;
- contatore risultati corretto e dati allineati (oggi 153 in pagina vs 217 in JSON);
- scheda più scansionabile: titolo, autori, anno, venue, abstract breve, azioni (`Leggi PDF`, `Scheda`, `DOI`, `Licenza`).

### Pagina saggio `/essays/<id>/`

Nuova pagina, essenziale:

- titolo, autori, anno, venue, tipo, lingua;
- abstract inglese e italiano (con indicazione della lingua originale se traduzione assente);
- DOI cliccabile, licenza, fonte;
- pulsante `Leggi PDF` + `Scarica`;
- **Come citare**: citazione pronta + export BibTeX/RIS (generati client-side, senza backend);
- collegamenti: opera collegata, saggi correlati, bibliografia.

Vantaggi: link stabili citabili, indicizzazione, chiarezza per entrambi i pubblici.

---

## 7. `/bibliography/`

Separare visivamente due cose che oggi sono mescolate:

1. **Opere di Mary Shelley** — sezioni pulite da Wikipedia (romanzi, viaggi, racconti, teatro, articoli, traduzioni, curatele, biografie, poesie, lettere, frammenti).
2. **Studi e risorse critiche** — le sezioni già aggiunte per Frankenstein e The Last Man, con tabelle ordinabili.

Pulizia necessaria:

- rimuovere residui di scraping (`<h2>-</h2>`, “ .” finali);
- uniformare lingua e intestazioni (non italiano nella pagina EN, non inglese non dichiarato nella pagina IT);
- rendere esplicito che la base deriva da Wikipedia (CC BY-SA 4.0) e che le sezioni critiche sono curate dal sito;
- controllare i link interni (oggi 2 link a pagine `PG65429.html` / `PG65455.html` mancanti).

---

## 8. `/reader/`

Il lettore funziona: non va riscritto. Miglioramenti incrementali:

- breadcrumb: Opera / edizione / volume;
- switch rapido tra edizioni della stessa opera (1818 ↔ 1831);
- pulsante “Scheda opera” e “Risorse critiche”;
- “Come citare questo testo”;
- mantenere toolbar fissa e controlli attuali.

---

## 9. `/about/`

Pagina di fiducia per entrambi i pubblici:

- cos’è il sito e per chi è;
- fonti (Project Gutenberg, Internet Archive, Wikisource, OpenAlex, Wikipedia);
- criteri di selezione dei saggi;
- licenze e riuso;
- metodo di aggiornamento e changelog;
- come citare il sito.

---

## 10. Modello dati: una sola fonte di verità

Oggi `data/essays.json` (217 record) e `essays.html` (153) sono disallineati. Proposta:

1. **JSON come sorgente unica**:
   - `works.json` — opere, generi, descrizioni IT/EN, edizioni/volumi.
   - `essays.json` — saggi normalizzati.
   - `paths.json` — percorsi di lettura e selezioni editoriali.
   - `site.json` — voci di navigazione, testi UI IT/EN.
2. **Generatore statico** (`tools/build.py` o Node) che produce:
   - pagine EN/IT;
   - pagine opera e saggio;
   - `search-index.json` per la ricerca client-side.
3. **Validazione** in build:
   - ogni `file` esiste davvero (o è URL esplicito);
   - ogni record ha `id`/slug stabile, `language`, `license` normalizzata, `type` normalizzato;
   - nessun link interno rotto;
   - conteggi coerenti tra home, cataloghi e JSON.

### Normalizzazioni consigliate

- `license`: enum chiuso (`public-domain`, `cc-by`, `cc-by-sa`, `cc-by-nc`, `cc-by-nc-sa`, `cc-by-nc-nd`, `cc-by-nd`, `open-access`, `copyright`, `other`).
- `type`: enum IT/EN con etichette UI separate (`article`, `review`, `book`, `book-chapter`, `critical-edition`, `biography`, `reference-entry`, `introductory-essay`, `monograph`, `guide`, ecc.).
- `language`: codice ISO (`en`, `it`, `fr`, `de`, `es`, `pt`, `zh`, `ja`…).
- `abstract`: `abstract_en`, `abstract_it`, `abstract_source_lang`; mai duplicare silenziosamente l’inglese nella pagina italiana senza etichetta.

---

## 11. Due percorsi, due bisogni

| Bisogno | Percorso | Pagine |
|---|---|---|
| “Ho sentito parlare di Frankenstein, da dove inizio?” | Home → Inizia da qui → percorso → opera → leggi | `/start/` → `/works/frankenstein/` → `/reader/` |
| “Voglio leggere tutti i romanzi di Mary Shelley” | Home → Opere → genere → opera | `/works/` → `/works/<id>/` |
| “Studio The Last Man: mi servono testi e critica” | Home → Opere → The Last Man → risorse critiche | `/works/last-man/` → `/essays/?work=last-man` |
| “Cerco un articolo su Frankenstein del 2024” | Home → Saggi → filtri anno/opera → pagina saggio → PDF/DOI | `/essays/` → `/essays/<id>/` |
| “Devo citare un saggio” | pagina saggio → Come citare → BibTeX/RIS | `/essays/<id>/` |
| “Che edizione di Frankenstein leggo?” | pagina opera → nota edizioni 1818/1831 | `/works/frankenstein/` |

---

## 12. Cosa non fare

- Non creare due siti o due menu separati “per accademici” e “per appassionati”.
- Non aggiungere dashboard, contatori animati o card colorate che rompano l’estetica editoriale.
- Non inventare contenuti biografici o citazioni: usare solo fonti verificabili e testi del corpus.
- Non lasciare il JSON e l’HTML scollegati: ogni contenuto pubblicato deve passare dal generatore.
- Non tradurre automaticamente gli abstract senza revisione: meglio etichettare la lingua originale che simulare un bilinguismo inesistente.

---

## 13. Roadmap di implementazione

### Fase 0 — Fondazioni (P0)
- Unificare JSON e HTML con generatore + validazione.
- Allineare i 217 record (oggi 153 in pagina).
- Recuperare/rimuovere i 4 PDF mancanti e i 2 link rotti.
- Normalizzare licenze, tipi, lingue; deduplicare.
- Correggere la pagina bibliografia (residui, lingua, link).

### Fase 1 — Doppio ingresso (P1)
- Nuova home a due porte + sezione “Da dove iniziare”.
- Nuova pagina `/start/` + `/mary-shelley/`.
- Pagine opera `/works/<id>/` con testo, edizioni e risorse critiche correlate.
- Pagine saggio `/essays/<id>/` con metadati, DOI, licenza e citazione.
- Catalogo saggi con filtri avanzati; fix link diretti dalla home.

### Fase 2 — Curatela e strumenti (P2)
- Percorsi di lettura tematici (`paths.json`).
- Dossier critici per opera.
- Export BibTeX/RIS, ricerca full-text, evidenziazioni.
- Pagina About/Metodo.
- Metriche di controllo: tempo al primo click su un testo, ricerche senza risultati, percorsi più usati, pagine saggio citate.

---

## 14. Criteri di accettazione

La proposta è realizzata quando:

- un visitatore nuovo capisce dalla home dove leggere e dove cercare;
- il lettore occasionale può arrivare a un testo in massimo 3 click;
- lo studioso può arrivare a un saggio, leggerlo, citarlo e risalire all’opera in massimo 3 click;
- IT ed EN hanno la stessa struttura e contenuti equivalenti;
- ogni conteggio mostrato nel sito corrisponde ai dati del generatore;
- nessun link interno o file referenziato è rotto.
