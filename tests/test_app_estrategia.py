"""Pruebas de la app Streamlit app_estrategia.py (9 secciones, proyectos.csv e inventario).

Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España (ORCID 0000-0001-8601-1963),
con asistencia de IA. Licencia MIT.
"""
import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app_estrategia.py"

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

SECCIONES = 9


def _proyectos():
    with (ROOT / "proyectos.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _run():
    at = AppTest.from_file(str(APP), default_timeout=120)
    at.run()
    return at


def test_proyectos_csv_esquema_y_coordenadas_en_espana():
    filas = _proyectos()
    assert len(filas) == 20
    assert len({f["Proyecto"] for f in filas}) == 20
    for f in filas:
        lat, lon = float(f["Latitud"]), float(f["Longitud"])
        assert 35.0 <= lat <= 44.5, f["Proyecto"]
        assert -10.0 <= lon <= 4.5, f["Proyecto"]
        assert float(f["Inversión_MEUR"]) >= 0, f["Proyecto"]


def test_inventario_en_data():
    with (ROOT / "data" / "table_20260925.csv").open(encoding="utf-8-sig", newline="") as f:
        filas = list(csv.DictReader(f))
    assert len(filas) == 4
    assert list(filas[0]) == ["Archivo", "Formato", "Uso"]


def test_nueve_secciones_sin_excepciones():
    at = _run()
    opciones = list(at.sidebar.radio[0].options)
    assert len(opciones) == SECCIONES
    for opt in opciones:
        at.sidebar.radio[0].set_value(opt).run()
        assert not at.exception, (opt, [e.value for e in at.exception])


def test_mapa_carga_los_20_proyectos():
    at = _run()
    at.sidebar.radio[0].set_value("🗺️ Mapa Interactivo").run()
    assert not at.exception
    assert not at.warning
    assert len(at.dataframe[0].value) == 20


def test_documentacion_lee_inventario_de_data():
    at = _run()
    at.sidebar.radio[0].set_value("📑 Documentación Técnica").run()
    assert not at.exception
    assert len(at.dataframe[0].value) == 4
    assert at.dataframe[0].value["Archivo"].iloc[0] == "Propuesta_Espana_Sin_Petroleo_2026.pdf"


def test_carta_y_aviso_legal_presentes():
    at = _run()
    at.sidebar.radio[0].set_value("✉️ Carta MITECO").run()
    texto = "\n".join(m.value for m in at.markdown)
    assert "MITECO" in texto and "Lázaro López Paz" in texto
    at.sidebar.radio[0].set_value("⚖️ Aviso Legal & PI").run()
    texto = "\n".join(m.value for m in at.markdown)
    assert "No constituye una comunicación oficial" in texto
