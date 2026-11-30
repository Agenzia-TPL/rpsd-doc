# Tasks — add-delibera-pages

Nessun task fa push, apre PR o tocca le impostazioni GitHub senza l'approvazione di Franco. Si lavora sul branch `add-delibera-pages`. Nessuna modifica a rpsd-tools in questa change: l'URL nel bundle si chiede a rpsd-tools (gruppo 3).

## 1. Script e template sul bundle minimo

- [x] 1.1 Creare `scripts/generate_delibera_pages.py` con caricamento del bundle (chiavi obbligatorie `generator`, `source`, `chapters`, `sections`), `render`, `compare`, `write`, `--check` e `--all` (D1). Verifica: `python scripts/generate_delibera_pages.py --help` mostra le due forme d'uso; un bundle senza `chapters` dà errore e uscita 1.
- [x] 1.2 Scrivere `templates/delibera/` (`index.md.j2`, `indicatori.md.j2`, `penali.md.j2`, `nav.yml.j2`, parziali dei blocchi) con front matter `generato`/`generato_da` e commento `GENERATED — DO NOT EDIT` (D2). Verifica: sul bundle minimo nascono le quattro pagine attese e il Capo senza indicatori porta «Nessun indicatore in questo Capo.».
- [x] 1.3 Implementare le ancore (D3) e il filtro `testo` con l'escape Markdown e le entità HTML (D4). Verifica: nel Markdown generato dal bundle minimo `14. La CMQ` diventa `14\. La CMQ`, `Dist_regolari` diventa `Dist\_regolari`, `<` diventa `&lt;`, e `Puntualità flex` ha l'ancora `puntualita-flex`.
- [x] 1.4 Scrivere `scripts/test_generate_delibera_pages.py`, parte 1 (D5.1): struttura, ancore, escape dei casi del brief (`14.`, `a)`, `i.`, `_`, `*`, `<`, `>`), Capo senza indicatori, `--check` che fallisce su una pagina modificata a mano e su un file in più, due generazioni byte per byte identiche. Verifica: `python scripts/test_generate_delibera_pages.py` passa.
- [x] 1.5 Provare le ancore di punto e di formula (D3) su una pagina di prova nello scratchpad costruita con `zensical build --strict`. Verifica: nell'HTML l'`id` del punto sta sul `<p>` e quello della formula sull'elemento prima del blocco `arithmatex`; se `attr_list` sul paragrafo non funziona, usare l'elemento vuoto per entrambi e annotarlo in design.md.

## 2. Configurazione, CI e documenti di progetto

- [x] 2.1 Aggiungere `docs/indicatori/delibera/` a `generated-paths.txt` con il commento sul bundle `data/normativa/art-delibera-53-2024/`. Verifica: `python scripts/check_conventions.py` passa e una pagina sotto `delibera/` senza `generato: true` fa fallire G1 (prova in `scripts/test_conventions.py` o a mano nello scratchpad).
- [x] 2.2 In `.github/workflows/pr.yml` aggiungere i passi `generate_delibera_pages.py --all --check` (job build), la parte 2 del test sul sito costruito e la parte 1 nel job spike (D5). Verifica: la lettura del file mostra i tre passi, con nomi in italiano come gli altri, e i comandi girano in locale.
- [x] 2.3 Aggiornare `rpsd-doc-site-design.md`: §0 (voce datata 29/11/2026 per `add-delibera-pages`), §3 (riga «Indicatori — delibera, CMQ, penali»: generata, `rpsd-tools doc-export` + `scripts/generate_delibera_pages.py`), §4.2 (`delibera/` generata, con `index.md`, `indicatori.md`, `penali.md`), §6 (`templates/delibera/`, `data/normativa/<fonte>/site.yaml`, `delibera/` GENERATO). Verifica: `grep -n "redazionale" rpsd-doc-site-design.md` non riferisce più `delibera/` a contenuto redazionale.
- [x] 2.4 Aggiornare `openspec/seed.md`: §3 (la change 8 si divide in `add-delibera-pages`, aggiunta il 29/11/2026, e `add-indicator-catalog` per catalogo e matrice) e §4.7 («Regulatory background» come nella spec di questa change). Verifica: la tabella del §3 ha le due righe e il §4.7 coincide con `specs/indicator-catalog/spec.md` per quel requisito.
- [x] 2.5 Aggiornare `CLAUDE.md`: `docs/indicatori/delibera/` fra le cartelle generate, con bundle `data/normativa/art-delibera-53-2024/site.yaml` da `rpsd-tools doc-export generate` e `scripts/generate_delibera_pages.py --all`; in «Source documents», la Delibera arriva come bundle da rpsd-tools. Verifica: lettura del diff.

## 3. Bundle da rpsd-tools e pagine

- [x] 3.1 Chiedere a Franco la modifica in rpsd-tools che aggiunge l'URL del PDF dell'ART al bundle `doc-site` e aspettare che sia su `main`. Verifica: il bundle generato da `main` ha l'URL in `source` e `generator` è ancora `rpsd-tools 0.8.0`. Se il nome della chiave non è `source.url`, adeguare `index.md.j2` e il bundle minimo dei test.
- [x] 3.2 Generare il bundle due volte da `main` di rpsd-tools in due cartelle dello scratchpad (`uv sync --all-packages`, `uv run rpsd-tools doc-export generate sources/art-delibera-53-2024 --out …`) e copiarlo in `data/normativa/art-delibera-53-2024/site.yaml` (D6). Verifica: `cmp` fra le due generazioni non trova differenze, il file comincia con `# GENERATED — DO NOT EDIT`, ci sono 11 Capi, 29 indicatori e 33 formule.
- [x] 3.3 Generare le pagine con `python scripts/generate_delibera_pages.py --all`. Verifica: `--all --check` passa e `docs/indicatori/delibera/` contiene solo `.nav.yml`, `index.md`, `indicatori.md`, `penali.md`.
- [x] 3.4 Eseguire `zensical build --strict` e la parte 2 del test (D5.2). Verifica: ogni paragrafo reso coincide con il bundle, le 33 formule sono elementi `arithmatex` con il LaTeX del bundle, tutte le ancore di indicatori, punti e formule esistono nell'HTML.
- [x] 3.5 Fare il commit di bundle e pagine con il trailer `Generato-da: rpsd-tools 0.8.0` e lo sha256 del bundle nel messaggio, senza attribuzioni AI (D6). Verifica: `python scripts/check_conventions.py --commits origin/main` passa.

## 4. Verifica finale

- [x] 4.1 Eseguire `zensical build --strict` e in locale i controlli di `pr.yml`: `check_conventions --commits origin/main`, `check_urls origin/main`, `check_versions --site site`, `check_navigation`, `check_release`, `generate_profile_pages --all --check`, `generate_delibera_pages --all --check` e tutti i test degli script. Verifica: nessun avviso e zero errori.
- [x] 4.2 Controllare nel sito servito con `zensical serve` le pagine `indicatori/delibera/`, `indicatori/delibera/indicatori/` e `indicatori/delibera/penali/`. Verifica: la sidebar della tab Indicatori mostra Delibera con le tre pagine; l'indice ha titolo, versione, sha256 e un link funzionante al PDF dell'ART; `#pot`, `#puntualita-flex` e `#misura-5-punto-3` portano al punto giusto; `\mathit{Puntualità}` è resa; le formule di POT e VAL non escono dalla colonna (altrimenti la regola `overflow-x: auto` del design, poi di nuovo build e controllo); «14.» e «a)» sono testo, non liste.
- [x] 4.3 Rimuovere `openspec/brief-pagine-delibera-da-rpsd-tools.md` (oggi non tracciato) e fare il commit degli artefatti della change, senza trailer. Verifica: `git status` non elenca più il brief.

## Workflow follow-up

- Push, PR e merge solo con l'approvazione di Franco.
- Dopo il merge: `/opsx:archive`.
- Release del sito: Franco decide quando fare il prossimo tag `vX.Y.Z`.
- Dopo la change di rpsd-tools sul catalogo: `add-indicator-catalog` con catalogo e matrice.
