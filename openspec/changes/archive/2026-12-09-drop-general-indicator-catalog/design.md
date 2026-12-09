# Design

## Context

- Il design del sito v0.3 (§1, tabella «Dalla v0.1 alla v0.2») divide l'indicatore in «definizione ART agnostica rispetto al contratto (generale)» e «declinazione per contratto». Da qui vengono `indicatori/catalogo/` e `indicatori/matrice/` (§4.2, §6), il rimando dal contratto al catalogo generale (§5.5) e la riga 8b del seed.
- In rpsd-tools il config del pilot ha `inputs/catalog.yaml`, con le definizioni indipendenti dal contratto, e `inputs/contracts.yaml`, con i valori per contratto. Il catalogo però viene da una sola gara e il suo indicatore principale, FID, è di tipo `contract`, con riferimenti all'allegato di gara.
- Delle due cartelle esiste solo la dichiarazione: `generated-paths.txt`, `CLAUDE.md` e i documenti di progetto. Nessuna pagina, nessun URL pubblicato.
- La tabella «Dalla v0.1 alla v0.2» del §1 è storia del documento e non si riscrive: la nuova decisione va in una voce del §0, come le precedenti.

## Goals / Non-Goals

**Goals:**
- Il piano (seed e design) e i file che lo applicano (`CLAUDE.md`, `generated-paths.txt`) dicono la stessa cosa: la sezione Indicatori è la Delibera, gli indicatori di Rapsodia stanno nei contratti.
- La pagina indice della sezione Indicatori non è più un segnaposto.

**Non-Goals:**
- Progettare le pagine di contratto oltre quanto serve a togliere il rimando al catalogo generale.
- Toccare la storia dei documenti: le voci del §0 e la tabella del §1 già scritte restano.

## Decisions

### D1. Rimuovere, non rinviare
Le due cartelle escono da `generated-paths.txt` e da `CLAUDE.md`, invece di restare come percorsi riservati. Se un giorno si farà un catalogo generale (con almeno due contratti), la change che lo introduce le rimetterà con il suo nome e il suo bundle. Tenerle dichiarate senza un piano lascerebbe in `CLAUDE.md` un divieto su cartelle che nessuno genera.
*Alternativa*: tenerle dichiarate. Scartata per quel motivo.

### D2. `Purpose` della spec corretto direttamente
OpenSpec non ha un delta per il `## Purpose`, e la change non cambia requisiti (`skip_specs: true`). Il `Purpose` di `openspec/specs/indicator-catalog/spec.md` si corregge nel commit della change. Testo nuovo:

> Defines the pages of the Indicatori section that publish the text of Delibera ART 53/2024 on the indicators and penalties. Rapsodia's own indicators, with their definitions, data and contract values, are documented in the pages of each contract, not in this capability.

Il nome della capability resta `indicator-catalog`: rinominarla toccherebbe la spec appena archiviata e i riferimenti nello script (`generate_delibera_pages.py`) per un guadagno solo di nome.

### D3. Seed §4.7: i requisiti escono con una nota
I quattro requisiti si tolgono dal §4.7 e al loro posto va una nota datata. La nota dice che il loro contenuto (definizione, grana e aggregazione, partizione, dati richiesti, matrice) passa alle pagine di contratto del secondo step, dove si specificherà con la capability `contracts`. Il vincolo «nessuna soglia nelle pagine generali» resta nelle regole del sito (`content-conventions`, config OpenSpec) e non dipende da questi requisiti.

### D4. Matrice e scheda nel contratto
- §5.4 del design: `dati/index.md` del contratto aggiunge la matrice indicatori del contratto × dataset (richiesto o no), con link alla scheda dell'indicatore. È la matrice che il §4.2 metteva nella parte generale.
- §5.5: la sezione «Definizione» della scheda di contratto riporta la definizione completa dal config (descrizione, formula, dataset, dimensioni, aggregazione), con il link al punto della Delibera se l'indicatore ne deriva. Quali campi e con quale schema resta alla decisione aperta 2b.
- §4.2, scheda di una regola: «Indicatori dipendenti» dà i codici degli indicatori, senza link a un catalogo.
- §10, decisione 7: cade l'opzione «solo rimando alla definizione generale». Resta aperta la scelta fra parametri risolti nella formula e altre forme.

### D5. Testo di `docs/indicatori/index.md`
Pagina redazionale breve, senza front matter di generazione:

```markdown
# Indicatori

Questa sezione pubblica il testo della [Delibera ART n. 53/2024, Allegato A](delibera/index.md),
che definisce gli indicatori di qualità del trasporto pubblico locale: gli indicatori per Capo,
con il punto della Misura che li definisce, e i criteri di applicazione delle penali.

Gli indicatori che Rapsodia calcola per un contratto, con la definizione, i dati richiesti, le
soglie e le penali, saranno documentati nelle pagine di quel contratto, nella sezione
[Contratti](../contratti/index.md).
```

Nessuna sigla del glossario, quindi S1 non scatta. Il link a `delibera/index.md` è verificato dal build strict.

## Risks / Trade-offs

- [Con il secondo contratto le definizioni comuni si ripetono in ogni contratto] → Accettato: ogni pagina di contratto è autosufficiente (§4.2, vincolo già scritto per le regole). Un catalogo generale si può estrarre dopo, perché generato, senza cambiare gli URL dei contratti.
- [Chi cerca «la definizione di FID» non ha una pagina generale] → Fino al secondo contratto la pagina di contratto è la definizione. La home e l'indice della sezione Indicatori dicono dove trovarla.
- [Riferimenti al catalogo dimenticati nei documenti] → Il task finale cerca `catalogo`, `matrice` e `add-indicator-catalog` nei file toccati. Restano solo le voci storiche (§0, §1, archivio delle change) e il catalogo delle regole di validazione, che è un'altra cosa.
