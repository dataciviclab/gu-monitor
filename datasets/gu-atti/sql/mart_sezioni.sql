-- Rubriche della Gazzetta per serie (partizione annuale).
-- ATTENZIONE: `sezione` ha due granularità — su P2/S5 è il secondo livello,
-- sulle altre serie il primo. Tenere `serie` nel grano; non confrontare sezioni
-- di serie diverse senza questa avvertenza.
SELECT
    serie,
    sezione,
    COUNT(*) AS atti,
    COUNT(DISTINCT tipo_atto) AS tipologie,
    COUNT(DISTINCT ente) AS enti
FROM clean_input
WHERE sezione IS NOT NULL AND trim(sezione) <> ''
GROUP BY serie, sezione
ORDER BY serie, atti DESC, sezione
