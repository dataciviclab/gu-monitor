"""Contratto del mart `gu_atti.mart_conversioni_dl` (Gazzetta → DL).

Il test esegue il vero SQL del mart su un fixture: una riga per DL, parsing
delle due formule (anche con data al 1° del mese), precedenza `convertito` in
caso di doppia formula e scarto delle righe non pertinenti.
"""

from pathlib import Path

import duckdb

SQL = Path(__file__).parent.parent / "datasets/gu-atti/sql/mart_conversioni_dl.sql"


def _riga(**override):
    base = {
        "id": "26A02832",
        "serie": "SG",
        "data_pubblicazione": "2026-06-03",
        "titolo": (
            "Mancata conversione del decreto-legge 3 aprile 2026, n. 42, "
            "recante: «Disposizioni urgenti in materia di prezzi petroliferi»."
        ),
        "urn_normattiva": None,
    }
    base.update(override)
    return base


def _esegui(tmp_path, righe):
    fixture = tmp_path / "gu_atti.parquet"
    con = duckdb.connect()
    values_sql = ",".join("(" + ",".join("?" for _ in range(5)) + ")" for _ in righe)
    params = [
        v
        for r in righe
        for v in (
            r["id"],
            r["serie"],
            r["data_pubblicazione"],
            r["titolo"],
            r["urn_normattiva"],
        )
    ]
    con.execute(
        "COPY (SELECT * FROM (VALUES "
        + values_sql
        + ") t(id, serie, data_pubblicazione, titolo, urn_normattiva)) "
        + f"TO '{fixture}' (FORMAT PARQUET)",
        params,
    )
    con.execute(f"CREATE VIEW clean_input AS SELECT * FROM read_parquet('{fixture}')")
    return con.execute(SQL.read_text()).fetchdf()


def test_una_riga_per_dl_e_parsing_delle_due_formule(tmp_path):
    df = _esegui(
        tmp_path,
        [
            _riga(),
            _riga(
                id="26G00226",
                data_pubblicazione="2026-11-16",
                titolo=(
                    "Conversione in legge, con modificazioni, del decreto-legge "
                    "17 settembre 2026, n. 162, recante disposizioni urgenti."
                ),
                urn_normattiva="urn:nir:stato:legge:2026-11-13;209",
            ),
            _riga(
                id="26G00999",
                data_pubblicazione="2026-11-17",
                titolo=(
                    "Conversione in legge del decreto-legge 1° marzo 2026, n. 22, "
                    "recante disposizioni urgenti."
                ),
                urn_normattiva="urn:nir:stato:legge:2026-11-16;210",
            ),
            _riga(
                id="26A00001",
                titolo="Concorso pubblico per il conferimento di incarichi.",
                urn_normattiva=None,
            ),
        ],
    )

    assert list(df.columns) == [
        "anno_dl",
        "numero_dl",
        "esito_gu",
        "data_pubblicazione",
        "atto_gu_id",
        "serie",
        "urn_normattiva",
        "titolo",
    ]
    assert len(df) == 3
    assert not df.duplicated(["anno_dl", "numero_dl"]).any()
    assert set(df["esito_gu"]) <= {"convertito", "mancata_conversione"}

    by_key = df.set_index(["anno_dl", "numero_dl"])
    assert by_key.loc[(2026, 42), "esito_gu"] == "mancata_conversione"
    assert str(by_key.loc[(2026, 42), "data_pubblicazione"])[:10] == "2026-06-03"
    assert by_key.loc[(2026, 162), "esito_gu"] == "convertito"
    assert by_key.loc[(2026, 162), "urn_normattiva"] == "urn:nir:stato:legge:2026-11-13;209"
    # Data al primo del mese ("1° marzo"): non deve perdere il DL.
    assert by_key.loc[(2026, 22), "esito_gu"] == "convertito"


def test_convertito_vince_sulla_mancata_per_la_stessa_coppia(tmp_path):
    df = _esegui(
        tmp_path,
        [
            _riga(
                id="26A00002",
                data_pubblicazione="2026-05-01",
                titolo="Mancata conversione del decreto-legge 2 marzo 2026, n. 5, recante.",
            ),
            _riga(
                id="26G00003",
                data_pubblicazione="2026-04-30",
                titolo="Conversione in legge del decreto-legge 2 marzo 2026, n. 5, recante.",
                urn_normattiva="urn:nir:stato:legge:2026-04-29;1",
            ),
        ],
    )
    assert len(df) == 1
    r = df.iloc[0]
    assert (r.anno_dl, r.numero_dl) == (2026, 5)
    assert r.esito_gu == "convertito"
    assert str(r.data_pubblicazione)[:10] == "2026-04-30"
    assert r.urn_normattiva == "urn:nir:stato:legge:2026-04-29;1"

def test_a_parita_di_esito_vince_la_pubblicazione_piu_recente(tmp_path):
    df = _esegui(
        tmp_path,
        [
            _riga(
                id="26G00010",
                data_pubblicazione="2026-04-30",
                titolo="Conversione in legge del decreto-legge 2 marzo 2026, n. 7, recante.",
                urn_normattiva="urn:nir:stato:legge:2026-04-29;old",
            ),
            _riga(
                id="26G00011",
                data_pubblicazione="2026-05-31",
                titolo="Conversione in legge del decreto-legge 2 marzo 2026, n. 7, recante.",
                urn_normattiva="urn:nir:stato:legge:2026-05-30;new",
            ),
        ],
    )
    assert len(df) == 1
    r = df.iloc[0]
    assert (r.anno_dl, r.numero_dl) == (2026, 7)
    assert r.esito_gu == "convertito"
    assert str(r.data_pubblicazione)[:10] == "2026-05-31"
    assert r.urn_normattiva == "urn:nir:stato:legge:2026-05-30;new"

