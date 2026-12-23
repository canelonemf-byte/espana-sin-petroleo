"""Pruebas de la app Streamlit app_estrategia.py (datos del borrador, inventario, secciones).

Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España (ORCID 0000-0001-8601-1963),
con asistencia de IA. Licencia MIT.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app_estrategia.py"

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest


def _run():
    at = AppTest.from_file(str(APP), default_timeout=120)
    at.run()
    return at


def test_inventario_existe_y_columnas():
    import pandas as pd
    df = pd.read_csv(ROOT / "data" / "table_20260925.csv", encoding="utf-8-sig")
    assert list(df.columns) == ["Archivo", "Formato", "Uso"]
    assert len(df) == 4


def test_cuatro_secciones_sin_excepciones():
    at = _run()
    opciones = list(at.sidebar.radio[0].options)
    assert len(opciones) == 4
    for opt in opciones:
        at.sidebar.radio[0].set_value(opt).run()
        assert not at.exception, (opt, [e.value for e in at.exception])


def test_dashboard_kpis_y_filtro():
    at = _run()
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Proyectos"] == "16"
    assert metricas["Tecnologías"] == "7"
    at.selectbox[0].set_value("H₂ verde").run()
    assert not at.exception
    assert {m.label: m.value for m in at.metric}["Proyectos"] == "5"


def test_documentacion_muestra_inventario_y_latex():
    at = _run()
    at.sidebar.radio[0].set_value("📑 Documentación Técnica").run()
    assert not at.warning
    assert len(at.dataframe[0].value) == 4
    assert "\\documentclass" in at.code[0].value
    assert len(at.get("download_button")) == 1


def test_carta_miteco_recuperada():
    at = _run()
    at.sidebar.radio[0].set_value("✉️ Carta MITECO").run()
    texto = "\n".join(m.value for m in at.markdown)
    assert "MITECO" in texto and "Lo que solicitamos" in texto
    assert len(at.get("download_button")) == 1


def test_inventario_ausente_da_aviso(tmp_path):
    # No se importa el módulo (ejecutaría Streamlit); se comprueba la función aislada.
    fuente = APP.read_text(encoding="utf-8")
    inicio = fuente.index("def cargar_metadatos_archivos")
    fin = fuente.index("def _ancho")
    import pandas as pd
    ns = {"Path": Path, "pd": pd, "INVENTARIO": ROOT / "data" / "table_20260925.csv", "COLUMNAS_INVENTARIO": ["Archivo", "Formato", "Uso"]}
    exec(fuente[inicio:fin], ns)
    df, aviso = ns["cargar_metadatos_archivos"](tmp_path / "no_existe.csv")
    assert df.empty and aviso.startswith("PENDIENTE")
    df, aviso = ns["cargar_metadatos_archivos"]()
    assert len(df) == 4 and aviso == ""
