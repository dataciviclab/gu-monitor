-- Atti normativi (codice_genere = 'G') a grano record.
--
-- Affianca `mart_normativi_urn` (che tiene solo gli atti con URN) per la
-- dashboard: elenco completo dei normativi, anche quando l'URN manca.
SELECT
    id,
    serie,
    data_pubblicazione,
    tipo_atto,
    estremi,
    titolo,
    ente,
    urn_normattiva
FROM clean_input
WHERE codice_genere = 'G'
ORDER BY data_pubblicazione DESC
