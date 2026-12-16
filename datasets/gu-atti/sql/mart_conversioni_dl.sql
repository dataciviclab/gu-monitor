-- Esito formale delle conversioni dei decreti-legge dalla Gazzetta Ufficiale.
-- Mart multi-anno del dataset `gu_atti` (years 2024-2026): `clean_input` è
-- l'unione dei clean locali dello stesso run, non la copia GCS precedente.
--
-- La Gazzetta pubblica due formule che nominano sempre il decreto per data e
-- numero (anche quando non c'è un link AKN o un URN):
--   * "Conversione in legge ... del decreto-legge D M Y, n. N" -> convertito
--   * "Mancata conversione del decreto-legge D M Y, n. N"      -> mancata_conversione
-- La data del titolo può essere al primo del mese ("1° marzo"): il `°?` la
-- accetta.
--
-- Grano: una riga per (anno_dl, numero_dl), PK. Se per la stessa coppia
-- esistono entrambe le formule (non atteso), vince `convertito` (stessa
-- precedenza che legal-graph applicava a valle); a parità, la pubblicazione
-- più recente. Gli stati parlamentari "in corso" non sono fatti GU e restano
-- fuori da questo mart.
WITH parsed AS (
    SELECT
        TRY_CAST(
            regexp_extract(titolo, 'decreto-legge\s+\d+°?\s+\S+\s+(\d{4}),\s*n\.\s*(\d+)', 1)
            AS INTEGER
        ) AS anno_dl,
        TRY_CAST(
            regexp_extract(titolo, 'decreto-legge\s+\d+°?\s+\S+\s+(\d{4}),\s*n\.\s*(\d+)', 2)
            AS INTEGER
        ) AS numero_dl,
        CASE
            WHEN titolo ILIKE 'Conversione in legge%' THEN 'convertito'
            ELSE 'mancata_conversione'
        END AS esito_gu,
        id AS atto_gu_id,
        serie,
        CAST(data_pubblicazione AS DATE) AS data_pubblicazione,
        NULLIF(urn_normattiva, '') AS urn_normattiva,
        titolo
    FROM clean_input
    WHERE (titolo ILIKE 'Conversione in legge%' OR titolo ILIKE 'Mancata conversione%')
      AND regexp_matches(titolo, 'decreto-legge\s+\d+°?\s+\S+\s+(\d{4}),\s*n\.\s*(\d+)')
),

ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY anno_dl, numero_dl
            ORDER BY CASE WHEN esito_gu = 'convertito' THEN 0 ELSE 1 END,
                     data_pubblicazione DESC,
                     atto_gu_id
        ) AS _rn
    FROM parsed
    WHERE anno_dl IS NOT NULL AND numero_dl IS NOT NULL
)

SELECT
    anno_dl,
    numero_dl,
    esito_gu,
    data_pubblicazione,
    atto_gu_id,
    serie,
    urn_normattiva,
    titolo
FROM ranked
WHERE _rn = 1
ORDER BY anno_dl DESC, numero_dl DESC
