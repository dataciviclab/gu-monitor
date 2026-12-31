-- Volume per serie, giorno e codice_genere (G = normativi, A = altri).
-- Affianca mart_atti_per_serie_giorno senza cambiarne grano/contratto.
SELECT
    serie,
    data_pubblicazione,
    codice_genere,
    COUNT(*) AS atti,
    COUNT(DISTINCT ente) AS enti
FROM clean_input
GROUP BY serie, data_pubblicazione, codice_genere
ORDER BY data_pubblicazione DESC, serie, codice_genere
