-- Enti che pubblicano di più, per serie e anno (partizione).
-- `ente` è NULL su P2/S5 (lì il campo della fonte è una rubrica): escluse.
SELECT
    ente,
    serie,
    COUNT(*) AS atti,
    COUNT(DISTINCT tipo_atto) AS tipologie,
    COUNT(DISTINCT sezione) AS sezioni
FROM clean_input
WHERE ente IS NOT NULL AND trim(ente) <> ''
GROUP BY ente, serie
ORDER BY atti DESC, ente, serie
