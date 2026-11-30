# Design

## Context

- Le pagine dei profili seguono già lo schema bundle → template: `data/profili/<profilo>/<versione>/site.yaml`, `scripts/generate_profile_pages.py`, `templates/profili/`, `--check` in `pr.yml`, test con bundle minimo in `scripts/test_generate_profile_pages.py`. Questa change ripete lo schema per la Delibera.
- Bundle (rpsd-tools `main`, merge `33bebaa`, rigenerato in prova il 29/11/2026, sha256 `34d06187…fe188f1`): `generator`, `source`, `chapters` (11 Capi; i Capi IX e XI non hanno la chiave `indicators`: il brief citava solo il IX, ma il totale di 29 indicatori torna), `sections` (solo `misura-5`, punti 1–9 come `sections` annidate senza titolo). Un blocco è `{text}` oppure `{formula: {anchor, latex}}`.
- Formule: 33 in tutto, 29 nei `text.blocks` degli indicatori e 4 nella Misura 5 (bundle da rpsd-tools `main` `1c77e01`, 01/12/2026: le graffe di t in Regolarità e di s in Puntualità sono ora un solo blocco `\begin{cases}`, come Kx nella Misura 5; prima erano 34 formule con paragrafi spezzati). La lista `formulas` di un indicatore è un sottoinsieme delle formule del suo testo: per Regolarità il punto contiene tre formule, per Puntualità due, e `formulas` ne cita una. Nessuna ancora di punto o di formula si ripete fra indicatori.
- `mkdocs.yml` ha `attr_list`, `md_in_html`, `toc`, `pymdownx.arithmatex` (generic) e MathJax 3 con `\[ \]` per i blocchi (`docs/assets/javascripts/mathjax.js`).
- `scripts/check_conventions.py` applica G1–G4 ai percorsi di `generated-paths.txt` e S1 (sigle del glossario linkate) a tutte le pagine; oggi il glossario non ha sigle.
- Il link al PDF dell'ART arriva in `source` dal bundle (decisione di Franco del 29/11/2026). Il nome della chiave lo sceglie rpsd-tools; qui si assume `source.url`.

## Goals / Non-Goals

**Goals:**
- Pagine ricostruibili byte per byte dal bundle, con `--check` in CI.
- Testo della Delibera identico al bundle nella pagina costruita, verificato da un test sull'HTML, non solo sul Markdown.
- Ancore stabili per indicatori, punti e formule.

**Non-Goals:**
- Riuso del codice dei profili attraverso un modulo comune: i due bundle hanno schemi diversi e il codice in comune è poco (caricamento, confronto, scrittura).
- Link dal testo della Delibera al glossario o ad altre pagine: il testo resta quello della fonte.

## Decisions

### D1. Script nuovo, non estensione di quello dei profili
`scripts/generate_delibera_pages.py` con la stessa interfaccia: `<bundle> <cartella> [--check]` e `--all`, che oggi è la sola coppia `data/normativa/art-delibera-53-2024/site.yaml` → `docs/indicatori/delibera/`. Template in `templates/delibera/` (`index.md.j2`, `indicatori.md.j2`, `penali.md.j2`, `nav.yml.j2` e parziali per i blocchi). Le funzioni `compare` e `write` si copiano, non si importano.
*Alternativa*: estendere `generate_profile_pages.py` con un secondo tipo di bundle. Scartata perché mescola due schemi di rpsd-tools e appesantisce lo script, i suoi test e il messaggio di errore in CI.

### D2. Tre pagine e la `.nav.yml` della cartella
- `index.md` «Delibera ART 53/2024»: titolo, versione, file, sha256 e link al PDF dell'ART da `source`; generatore; elenco degli 11 Capi con link alla loro sezione in `indicatori.md` e numero di indicatori; link a `penali.md`.
- `indicatori.md` «Indicatori»: un titolo `##` per Capo (`{#capo-i}`…), un titolo `###` per indicatore («POT — Conformità della potenzialità del servizio», o solo il nome senza codice), la riga «Misura 10, punto 2» con il titolo della Misura, poi i blocchi del testo. I Capi senza indicatori (IX e XI) portano la frase fissa «Nessun indicatore in questo Capo.». Sotto il titolo dell'indicatore la riga «Riferimento: Misura 10, punto 2 · «titolo della Misura»»: il titolo della Misura è fra virgolette perché nel bundle a volte finisce con il punto.
- `penali.md` «Penali»: titolo della Misura 5 e i punti 1–9 in ordine.
- `.nav.yml`: `index.md`, `indicatori.md`, `penali.md`. La `.nav.yml` di `docs/indicatori/` con `"*"` mostra `delibera/` senza modifiche.

Ogni pagina ha il front matter `generato: true` e `generato_da: <generator>` e il commento `GENERATED — DO NOT EDIT · doc-export art-delibera-53-2024 · <version>`, come i profili (G1).

### D3. Ancore
- Capi: `anchor` del bundle (`capo-i`).
- Indicatori: il codice in minuscolo, così com'è (`pot`, `h_ctr`, `info_an`); senza codice, il nome in minuscolo senza accenti, con `-` al posto degli spazi (`regolarita`, `puntualita`, `puntualita-flex`, `affidabilita`). La regola sta nello script e il test fissa l'elenco delle 29 ancore: se un cambio del bundle ne cambia una, il test fallisce.
- Punti e formule: `anchor` del bundle (`misura-10-punto-2`, `misura-8-punto-1-formula-1`). Il punto ha l'ancora sul suo primo paragrafo, con `{: #… }` di `attr_list` su una riga a parte subito dopo il paragrafo (provato con Zensical il 29/11/2026: `{#…}` in coda alla stessa riga non viene applicato); se il punto comincia con una formula, su un elemento vuoto. La formula ha l'ancora su un elemento vuoto `<span id="…"></span>` subito prima del blocco `\[ \]`, perché `attr_list` non si applica al blocco di arithmatex.
*Alternativa*: titoli per ogni punto. Scartata: il numero del punto è già nel testo («14. La CMQ…») e un titolo lo ripeterebbe.

### D4. Testo alla lettera con escape Markdown
Un filtro `testo` applicato a ogni blocco `{text}`:
- backslash davanti ai caratteri con un significato nel Markdown: `\ ` `` ` `` `*` `_` `{` `}` `[` `]` `#` `+` `-` `!` `|`; il `.` solo dopo un numero a inizio paragrafo. Niente backslash davanti a `(` e `)`: `\(` aprirebbe una formula di arithmatex (provato il 29/11/2026);
- `&`, `<`, `>` e `$` come entità HTML (`&amp;`, `&lt;`, `&gt;`, `&#36;`), perché Python-Markdown non li protegge con il backslash e `$` può aprire una formula;
- spazi multipli e a capo ridotti a uno spazio.

Così «14. La CMQ…» diventa `14\. La CMQ…` e non apre una lista. I paragrafi restano Markdown, come le celle delle pagine dei profili, e la ricerca li indicizza come testo.
*Alternativa*: paragrafi in HTML grezzo (`<p>` con `html.escape`). Funziona, ma è una seconda via di resa accanto a quella dei profili; si tiene come ripiego se l'escape non basta su qualche paragrafo.

Le formule si scrivono come blocco `\[` / LaTeX / `\]` separato da righe vuote, senza modifiche al LaTeX.

### D5. Verifica sull'HTML costruito
Il test `scripts/test_generate_delibera_pages.py` fa due cose:
1. su un bundle minimo: struttura delle pagine, ancore, escape dei casi del brief (`14.`, `a)`, `i.`, `_`, `*`, `<`, `>`), Capo senza indicatori, ripetibilità della generazione;
2. sul sito costruito con il bundle vero: per ognuno dei paragrafi, il testo del `<p>` corrispondente (tag tolti, entità risolte) coincide con il blocco del bundle; per ognuna delle 33 formule c'è un elemento `arithmatex` con il LaTeX del bundle e l'ancora esiste.

La parte 2 gira in CI dopo `zensical build --strict`, nel job che ha già il sito.

### D6. Bundle e trailer
Il bundle si copia in `data/normativa/art-delibera-53-2024/site.yaml` da `uv run rpsd-tools doc-export generate sources/art-delibera-53-2024 --out <cartella>` su `main` di rpsd-tools, con la versione che contiene l'URL. Lo sha256 del bundle copiato si scrive nel messaggio di commit. Commit che toccano `docs/indicatori/delibera/`: trailer `Generato-da: rpsd-tools 0.8.0` (G3).

## Risks / Trade-offs

- [rpsd-tools non ha ancora l'URL nel bundle] → I task di generazione aspettano; tutto il resto (script, template, test sul bundle minimo, documenti di progetto) si può fare prima. Se il nome della chiave non è `source.url`, si cambia il template.
- [Formule larghe (POT, VAL) escono dalla colonna] → Si controlla nel sito costruito; se escono, una regola in `extra.css` con `overflow-x: auto` sul blocco `.arithmatex`, che Zensical e Material supportano entrambi.
- [`\mathit{Puntualità}` non resa da MathJax] → Si controlla nel sito costruito. Se MathJax non la rende, ci si ferma e si chiede a Franco: il LaTeX è confermato e non si cambia in rpsd-doc.
- [Il controllo S1 chiederà link al glossario nel testo della Delibera, quando il glossario avrà sigle come CMQ o PMR] → Oggi non scatta. Quando il glossario avrà sigle, S1 dovrà escludere le pagine della Delibera; è un cambio di `content-conventions` da fare allora, in una change a parte.
- [L'escape Markdown copre un carattere in più o in meno del necessario] → Il test D5.2 confronta il testo reso con il bundle, paragrafo per paragrafo: un errore di escape lo fa fallire.
- [`indicatori.md` è lunga (29 indicatori, ~60 KB di testo)] → Il limite di 1500 parole vale solo per le pagine redazionali; la pagina ha un titolo per Capo e per indicatore, quindi l'indice laterale della pagina basta a orientarsi.

## Migration Plan

Nessuna migrazione: le pagine sono nuove e `docs/indicatori/index.md` non cambia. Si pubblicano con il prossimo tag di release del sito. Per tornare indietro basta togliere la cartella, il bundle e la riga di `generated-paths.txt`: nessun URL è stato ancora pubblicato.
