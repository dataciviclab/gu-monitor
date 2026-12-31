# Note tecniche — gu_atti

## Fonte

- Gazzetta Ufficiale della Repubblica Italiana (IPZS), 7 serie: SG, S1, S2, S3,
  S4, S5, P2.
- L'event log è catturato da `scripts/collect.py` / `scripts/gu_source.py` e
  tenuto in `data/gu_acts.parquet` (store su GCS); il toolkit legge il file con
  `type: local_file`. Nessuna richiesta di rete nel run pipeline.
- Licenza, attribuzione e disclaimer sono in `dataset.yml` e `README.md`.

## Struttura

- Clean: 98.764 righe, 13 colonne, partizioni 2024 (38.166), 2025 (32.687),
  2026 (27.911); il filtro `{year}` è sull'anno di pubblicazione.
- Mart: `mart_atti_per_serie_giorno`, `mart_atti_per_tipo`,
  `mart_normativi_urn` (rispettivamente 917/907/812, 33/33/33 e 226/219/230
  righe nelle partizioni 2024/2025/2026 del snapshot locale) e
  `mart_conversioni_dl` multi-anno (flat a livello dataset, 97 righe su
  2024-2026: 87 `convertito`, 10 `mancata_conversione`; `anno_dl` 2023-2026).
- Mart aggiunti (2026-12-31): `mart_atti_per_ente` (ente × serie: atti,
  tipologie, sezioni; esclude `ente` NULL su P2/S5), `mart_sezioni`
  (serie × sezione: atti, tipologie, enti; attenzione alla granularità mista
  P2/S5), `mart_atti_per_serie_giorno_genere` (serie × giorno ×
  `codice_genere`: atti, enti; affianca `mart_atti_per_serie_giorno` senza
  cambiarne il grano), `mart_normativi` (record-level di tutti gli atti
  `codice_genere='G'`, anche senza URN; affianca `mart_normativi_urn` che
  filtra gli URN presenti).

## Grano e chiave

- Clean: un record per atto, chiave `[id, serie]` (0 duplicati, 0 null).
  Il solo `id` non è unico: 3 codici redazionali sono riusati in due serie per
  atti distinti (`24A00906`, `24E04094`, `25A00676`); non deduplicare su `id`.
- Mart:
  - `mart_atti_per_serie_giorno`: chiave `[serie, data_pubblicazione]`;
  - `mart_atti_per_tipo`: chiave `[tipo_atto]`;
  - `mart_normativi_urn`: chiave `[id, serie]`;
  - `mart_normativi`: chiave `[id, serie]`;
  - `mart_conversioni_dl`: chiave `[anno_dl, numero_dl]`, una riga per
    decreto-legge; se esistono entrambe le formule vince `convertito` (a parità
    la pubblicazione più recente).

## Qualità

- Null nel clean: `estremi` 5, `ente` 43.540, `sezione` 1.185,
  `urn_normattiva` 98.089; tutte le altre colonne 0.
- `codice_genere`: `G` = codici `AAGG######` (gli unici indicizzati da
  Normattiva, con URN), `A` = tutto il resto; non è un semplice prefisso
  dell'anno (P2 inizia con `TX`).
- `urn_normattiva` è valorizzato solo sugli atti normativi; il campo
  `link_normattiva` esiste nello store ma non è esposto nel clean.

## Cautele

- `ente` è NULL su P2/S5: lì il campo `emettitore` della fonte è una rubrica,
  non un ente. Su S1/S2 è una costante (`CORTE COSTITUZIONALE`,
  `UNIONE EUROPEA`).
- `sezione` ha due granularità: su P2/S5 è la rubrica di secondo livello
  (`Convocazioni di assemblea`), sulle altre serie quella di primo livello
  (`LEGGI ED ALTRI ATTI NORMATIVI`). Un `GROUP BY sezione` misto tra serie
  confronta livelli diversi.
- `link` è l'URL della pagina di dettaglio; il testo non è autentico, l'unico
  testo definitivo è quello pubblicato sulla Gazzetta a mezzo stampa.
