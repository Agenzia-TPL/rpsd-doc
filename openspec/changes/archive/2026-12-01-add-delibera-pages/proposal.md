# Proposal

## Why

La sezione Indicatori è ancora un segnaposto. rpsd-tools ora estrae alla lettera dal PDF della Delibera ART 53/2024, Allegato A, l'elenco dei 29 indicatori e la Misura 5 sulle penali, con ancore stabili e le formule trascritte in LaTeX e confermate da Franco (29/11/2026; 33 dopo la correzione delle graffe del 01/12/2026). Queste pagine si possono quindi pubblicare come contenuto generato, con lo stesso schema dei profili: i dati vengono da rpsd-tools, i template stanno in rpsd-doc. Fonte: `openspec/brief-pagine-delibera-da-rpsd-tools.md`.

## What Changes

- Nuova cartella generata per intero `docs/indicatori/delibera/`, prodotta dal bundle `data/normativa/art-delibera-53-2024/site.yaml` di `rpsd-tools doc-export generate`:
  - `index.md`: fonte (titolo, versione, file e sha256 del PDF, link al PDF sul sito dell'ART) ed elenco degli 11 Capi;
  - `indicatori.md`: i 29 indicatori per Capo, ciascuno con codice (solo se la Delibera lo dà), nome, Misura e punto citati e il testo del punto con le formule;
  - `penali.md`: il testo integrale della Misura 5 «Criteri di applicazione delle penali», punti 1–9;
  - `.nav.yml` della cartella.
- Nuovo script `scripts/generate_delibera_pages.py`, sul modello di `scripts/generate_profile_pages.py`, con template in `templates/delibera/`, modalità `--check` in CI e test.
- Ogni indicatore ha un'ancora stabile decisa in rpsd-doc (il bundle non ne ha): codice in minuscolo, oppure il nome senza accenti per i quattro indicatori senza codice.
- Il testo della Delibera è reso alla lettera: numeri di punto e lettere di elenco non diventano liste Markdown, i caratteri speciali del Markdown sono protetti.
- `generated-paths.txt` dichiara `docs/indicatori/delibera/`; i commit che la toccano portano il trailer `Generato-da: rpsd-tools 0.8.0`.
- Documenti di progetto aggiornati: design del sito §0, §3 (riga «Indicatori — delibera, CMQ, penali»: generata), §4.2 e §6 (albero `delibera/`, `data/normativa/`, `templates/delibera/`); seed §3 (la change 8 si divide: questa change e, dopo, `add-indicator-catalog` con catalogo e matrice) e §4.7 (requisito «Regulatory background» adattato); `CLAUDE.md` (cartelle generate e fonti).

**Dipendenza da rpsd-tools.** Il link al PDF sul sito dell'ART deve arrivare nel bundle (decisione di Franco del 29/11/2026): rpsd-tools aggiunge l'URL della fonte, oggi nel suo manifest, al bundle e allo schema `contracts/doc-site.schema.json`. Il bundle si genera da `main` di rpsd-tools, senza release, e il suo campo `generator` resta `rpsd-tools 0.8.0`. Finché la modifica non è su `main` di rpsd-tools, questa change non si può completare.

## Sezioni del design implementate

- §3 Origine dei contenuti: riga «Indicatori — delibera, CMQ, penali», da redazionale a generata (`rpsd-tools doc-export` + `scripts/generate_delibera_pages.py`).
- §4.2 Parte generale, Indicatori: sottocartella `delibera/`.
- §6 Struttura del repository: `data/normativa/`, `templates/delibera/`, `docs/indicatori/delibera/` generata.

## Tipo di contenuto

Contenuto **generato** (`docs/indicatori/delibera/`) e la sua **infrastruttura di build** (script, template, controllo in CI, `generated-paths.txt`). Nessuna pagina redazionale nuova; `docs/indicatori/index.md` resta com'è.

## Capabilities

### New Capabilities

- `indicator-catalog`: la capability del seed §4.7. Questa change ne porta solo la parte sulla Delibera. Requisiti:
  - «Regulatory background» **adattato** rispetto al seed: il sito pubblica il testo della Delibera sugli indicatori e la Misura 5, citando Misura e punto; CMQ e livelli minimi non sono pubblicati (decisione 2 del brief);
  - **aggiunti** rispetto al seed, sul modello di «Generated catalog» e dei requisiti di `profile-docs`: pagine della Delibera generate da un bundle committato; testo alla lettera; elenco degli indicatori come nella Delibera; ancore stabili; fonte identificata.

  I requisiti «One page per indicator», «Contract-agnostic definitions», «Generated catalog» e «Indicator to data matrix» restano alla change `add-indicator-catalog`.

### Modified Capabilities

Nessuna. La resa delle formule è già richiesta da `site-platform` («Mathematical formulas»), le pagine generate identificabili e gli URL stabili da `content-conventions`: questa change li applica senza cambiarli.

## Fuori scope

- Catalogo delle definizioni (`docs/indicatori/catalogo/`) e matrice indicatori × dataset (`docs/indicatori/matrice/`): change `add-indicator-catalog`, dopo la change corrispondente in rpsd-tools.
- Resto della Delibera: Titoli I e II, livelli minimi, Piani, Misure diverse dalla 5 oltre ai punti citati dagli indicatori.
- Codici inventati per gli indicatori senza codice (Regolarità, Puntualità, Puntualità flex, Affidabilità); i codici REG1–REG5 del foglio di Franco.
- Una pagina redazionale su CMQ e livelli minimi.
- Release di rpsd-tools; modifiche a rpsd-tools (l'URL nel bundle è chiesto a rpsd-tools, non fatto qui).
- Release del sito: la pubblicazione segue il prossimo tag `vX.Y.Z`, fuori da questa change.

## Impact

- Nuovi: `data/normativa/art-delibera-53-2024/site.yaml`, `scripts/generate_delibera_pages.py`, `scripts/test_generate_delibera_pages.py`, `templates/delibera/`, `docs/indicatori/delibera/`.
- Modificati: `.github/workflows/pr.yml` (check e test della generazione), `generated-paths.txt`, `rpsd-doc-site-design.md`, `openspec/seed.md`, `CLAUDE.md`.
- Rimosso a fine change: `openspec/brief-pagine-delibera-da-rpsd-tools.md`, superato dagli artefatti.
- Dipendenze: nessuna nuova (PyYAML e Jinja2 sono già usati); MathJax e `pymdownx.arithmatex` già configurati.
