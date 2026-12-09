# Tasks — drop-general-indicator-catalog

Nessun task fa push, apre PR o tocca le impostazioni GitHub senza l'approvazione di Franco. Si lavora sul branch `drop-general-indicator-catalog`. Nessuna modifica a rpsd-tools.

## 1. Seed

- [x] 1.1 `openspec/seed.md` §2: la riga `indicator-catalog` diventa «Pagine sulla Delibera ART 53/2024: indicatori per Capo e Misura 5 sulle penali». Verifica: lettura del diff.
- [x] 1.2 §3: la riga 8b resta barrata (`~~add-indicator-catalog~~`) con «tolta il 01/12/2026: gli indicatori di Rapsodia stanno nelle pagine di contratto (secondo step), decisione di Franco»; la riga 8 non dice più «dividendo il change 8». Verifica: la tabella ha ancora una riga 8b, barrata, e nessuna change attiva per il catalogo.
- [x] 1.3 §4.7: tolti «One page per indicator», «Contract-agnostic definitions», «Generated catalog», «Indicator to data matrix»; al loro posto la nota del design D3. «Regulatory background» e la sua nota del 29/11 restano. Verifica: il §4.7 coincide con `openspec/specs/indicator-catalog/spec.md` per l'unico requisito.
- [x] 1.4 §5: il punto «Change 8» è barrato come gli altri chiusi, con «non serve più: catalogo generale tolto il 01/12/2026». Verifica: lettura del diff.

## 2. Design del sito

- [x] 2.1 `rpsd-doc-site-design.md` §0: voce «Indicatori nei contratti (1 dicembre 2026, change `drop-general-indicator-catalog`)» con la decisione, il motivo e i paragrafi toccati. La voce del 29/11 resta com'è. Verifica: lettura del diff.
- [x] 2.2 §3: tolta la riga «Indicatori — catalogo definizioni»; la frase dopo lo schema del bundle diventa «Il catalogo delle regole (ipotesi B) arriva con un bundle analogo, non legato a un contratto.». Verifica: lettura del diff.
- [x] 2.3 §4.2: «Indicatori — il testo della Delibera ART 53/2024, valido per tutti i contratti.»; albero con il solo `delibera/`; tolti il paragrafo sulla pagina di indicatore generale e «Da decidere…»; la frase su «Strutture per indicatori ART» rimanda ai requisiti dati del contratto senza la matrice generale; nella scheda della regola, «Indicatori dipendenti» = «Codici degli indicatori che ne dipendono» (D4). Verifica: lettura del diff.
- [x] 2.4 §5.4 e §5.5 secondo D4: matrice in `dati/index.md` del contratto; «Definizione» della scheda con la definizione completa dal config e il link alla Delibera. Aggiunti in apply, per coerenza con D4: §7 punto 2 senza l'esempio «Contratti che applicano questo indicatore»; §8 «Il contratto rimanda, non copia» limitato a ciò che è generale (profili, Delibera, regole). Verifica: lettura del diff.
- [x] 2.5 §6: albero del repo senza `data/catalogo/`, `indicatori/catalogo/`, `indicatori/matrice/`. §9: voce 6 «Indicatori: pagine sulla delibera.». §10: decisione 5 barrata con «chiusa il 01/12/2026: niente catalogo generale»; decisione 7 senza l'opzione del rimando. §11: il `CLAUDE.md` suggerito senza `catalogo/` e `matrice/`. Verifica: lettura del diff.

## 3. File del repo

- [x] 3.1 `CLAUDE.md`: `docs/indicatori/catalogo/` e `docs/indicatori/matrice/` tolti dall'elenco «NEVER edit by hand». Verifica: lettura del diff.
- [x] 3.2 `generated-paths.txt`: tolte le due righe. Verifica: `python scripts/check_conventions.py` passa e `python scripts/test_conventions.py` passa senza modifiche.
- [x] 3.3 `openspec/specs/indicator-catalog/spec.md`: `## Purpose` con il testo di D2. Verifica: `openspec validate indicator-catalog --type spec` passa.
- [x] 3.4 `docs/indicatori/index.md` con il testo di D5. Verifica: `python scripts/check_conventions.py` passa (pagina redazionale, sotto le 1500 parole).

## 4. Verifica finale

- [x] 4.1 `grep -rn -i "catalogo\|matrice\|add-indicator-catalog"` su seed, design, `CLAUDE.md`, `generated-paths.txt` e `docs/` (escluse le cartelle dei profili): restano solo voci storiche (§0, §1), il catalogo delle regole di validazione e le righe barrate. Verifica: elenco delle righe rimaste annotato nel riepilogo dell'apply.
- [x] 4.2 `zensical build --strict` e i controlli locali di `pr.yml` (`check_conventions --commits origin/main`, `check_urls origin/main`, `check_navigation`, `check_versions --site site`, `check_release`, i due `--all --check` e i test degli script). Verifica: nessun avviso, zero errori.
- [x] 4.3 Controllo nel sito servito (`zensical serve`, già attivo su 127.0.0.1:8765): `indicatori/` mostra il nuovo testo, i due link funzionano, la sidebar della tab Indicatori ha la pagina indice e Delibera. Verifica: pagina vista nel browser.
- [x] 4.4 Commit senza trailer (nessun percorso generato toccato) e senza attribuzioni AI. Verifica: `check_conventions --commits origin/main` passa.

## Workflow follow-up

- Push, PR e merge solo con l'approvazione di Franco; poi `/opsx:archive` (`skip_specs`: nessuna sincronizzazione).
- Prossimi passi possibili: release del sito con le pagine sulla Delibera; secondo step (Contratti) quando il modello del config è consolidato.
