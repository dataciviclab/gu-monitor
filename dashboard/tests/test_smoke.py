"""Smoke test della dashboard: compila le pagine e legge il registry."""

from __future__ import annotations

import json
import py_compile
from pathlib import Path

import pytest

pytestmark = pytest.mark.smoke

DASH = Path(__file__).resolve().parent.parent
ROOT = DASH.parent
REGISTRY = ROOT / "registry" / "registry.json"

MODULI = [
    DASH / "app.py",
    DASH / "sources.py",
    *sorted((DASH / "pages").glob("*.py")),
]


@pytest.mark.parametrize("path", MODULI, ids=lambda p: p.name)
def test_compila(path: Path):
    py_compile.compile(str(path), doraise=True)


def test_registry_esiste_e_contiene_il_dataset():
    assert REGISTRY.exists(), "registry/registry.json mancante"
    reg = json.loads(REGISTRY.read_text())
    slug = {d["slug"] for d in reg.get("datasets", [])}
    assert "gu_atti" in slug


def test_requirements_allineato_al_pyproject():
    req = (DASH / "requirements.txt").read_text()
    assert "streamlit" in req
    assert "plotly" in req


def test_pagine_girano_senza_eccezioni():
    """Esegue le pagine davvero: una query su una colonna rimossa passa il
    py_compile ma esplode qui (è il caso topic_str)."""
    import sys

    AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
    sys.path.insert(0, str(DASH))

    import sources  # fuori dal try: un ImportError è una rottura, non un skip

    try:
        colonne = sources.load_mart("mart_normativi", sources.YEAR_DEFAULT).columns
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"MART non raggiungibile: {e}")

    if "urn_normattiva" not in colonne:
        pytest.skip("MART normativi non ancora pubblicato")

    for page in sorted((DASH / "pages").glob("*.py")):
        at = AppTest.from_file(str(page), default_timeout=120)
        at.run()
        assert not at.exception, f"{page.name}: {[e.value for e in at.exception][:1]}"
