# Proposal — drop-general-indicator-catalog

## Why

Il piano prevedeva un catalogo generale degli indicatori (`docs/indicatori/catalogo/`) e una matrice generale indicatori × dataset (`docs/indicatori/matrice/`), come change 8b `add-indicator-catalog`. Preparando il brief per rpsd-tools (01/12/2026) è venuto fuori che non c'è una base per farli:

- gli indicatori che Rapsodia calcola stanno in `inputs/catalog.yaml` di rpsd-tools. Sono 14, quelli del pilot, presi dal master «Indicatori gara 1», cioè da una sola gara. L'indicatore principale, FID, è di tipo `contract` e rimanda a un allegato di gara (`contract_ref: All.7 §2.3.10`);
- i 29 indicatori della Delibera non hanno una fonte che si possa pubblicare per grana, partizione e dati richiesti.

Decisione di Franco del 01/12/2026: niente catalogo generale né matrice generale. Gli indicatori si documentano nelle pagine di ogni contratto (secondo step), con la definizione presa dal config e i valori del contratto. La sezione Indicatori resta il testo della Delibera ART 53/2024, già pubblicato con `add-delibera-pages`. Un catalogo generale si potrà valutare quando ci saranno almeno due contratti, partendo da quello che hanno in comune.

## What Changes

Documenti di progetto (piano e design):
- `openspec/seed.md`:
  - §2: la capability `indicator-catalog` copre solo la Delibera;
  - §3: la riga 8b `add-indicator-catalog` esce dal piano, con la data e il motivo;
  - §4.7: restano solo «Regulatory background»; «One page per indicator», «Contract-agnostic definitions», «Generated catalog» e «Indicator to data matrix» escono, con una nota che li rimanda al secondo step (contratti);
  - §5: il punto aperto «Change 8» è chiuso.
- `rpsd-doc-site-design.md`:
  - §0: nuova voce datata 01/12/2026;
  - §3: tabella delle origini senza la riga «Indicatori — catalogo definizioni» e bundle senza il catalogo indicatori generale;
  - §4.2: albero `indicatori/` solo con `delibera/`, tolti il paragrafo sulla pagina di indicatore generale e il «Da decidere» sugli indicatori base; matrice e scheda delle regole non rimandano più a un catalogo indicatori;
  - §5.4 e §5.5: matrice indicatori × dataset nelle pagine del contratto e scheda dell'indicatore di contratto con la definizione completa invece del rimando al catalogo generale;
  - §6: albero del repo senza `catalogo/`, `matrice/` e `data/catalogo/`;
  - §9: voce 6 della roadmap;
  - §10: decisione 5 chiusa, decisione 7 senza l'opzione del rimando alla definizione generale;
  - §11: `CLAUDE.md` suggerito.
- `CLAUDE.md`: `docs/indicatori/catalogo/` e `docs/indicatori/matrice/` escono dall'elenco delle cartelle generate.
- `generated-paths.txt`: tolte le righe `docs/indicatori/catalogo/` e `docs/indicatori/matrice/`.
- `openspec/specs/indicator-catalog/spec.md`: il `## Purpose` non annuncia più catalogo e matrice. I requisiti non cambiano.

Pagina redazionale:
- `docs/indicatori/index.md`: il segnaposto «Sezione in preparazione» diventa una pagina breve che porta alle pagine sulla Delibera e dice che gli indicatori di Rapsodia per contratto staranno nella sezione Contratti.

Tipo di contenuto: documenti di progetto, una pagina **redazionale** e una riga di configurazione dei controlli (`generated-paths.txt`). Nessuna pagina generata, nessun template né script, nessun bundle. Sezioni del design applicate: §3, §4.2, §5.4, §5.5, §6 nella nuova forma.

## Capabilities

### New Capabilities
_Nessuna._

### Modified Capabilities
_Nessuna._ La spec `indicator-catalog` ha solo i requisiti sulla Delibera, che restano. I requisiti del catalogo erano solo nel seed e non sono mai entrati in una spec. Cambia solo il `## Purpose`, che un delta non modifica: si corregge direttamente (design D2). Per questo `skip_specs: true`.

## Impact

- I file elencati sopra. URL pubblicati: nessuno cambia. `indicatori/catalogo/` e `indicatori/matrice/` non sono mai esistiti.
- `scripts/check_conventions.py` legge `generated-paths.txt`: con due righe in meno, `catalogo/` e `matrice/` non sono più percorsi generati. Oggi non esistono, quindi l'esito non cambia. `scripts/test_conventions.py` usa un proprio elenco di prova con `catalogo/` e non va toccato.
- rpsd-tools: nessuna modifica. Il brief sul catalogo, che non aveva commit, è stato cancellato il 01/12/2026.

## Out of scope

- La sezione Contratti e lo schema del bundle di contratto (secondo step, decisione aperta 2b): questa change dice solo dove andranno gli indicatori, non come si generano.
- Le regole di validazione (decisione aperta 2c): restano le due ipotesi A e B.
- Le pagine sulla Delibera e la spec `indicator-catalog`, salvo il `Purpose`.
- La release del sito.
