"""Pruebas de los prototipos qaoa_simulador_ano1.py y lora_agscore_pipeline.py.

Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España (ORCID 0000-0001-8601-1963),
con asistencia de IA. Licencia MIT.
"""
import csv
import importlib.util
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _cargar(nombre):
    spec = importlib.util.spec_from_file_location(nombre, ROOT / nombre)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


def test_lora_lee_cache_del_repo_y_audita_proyectos():
    lora = _cargar("lora_agscore_pipeline.py")
    resultados = lora.run_pipeline()
    assert resultados[0].status == "OK"
    assert resultados[0].payload["ruta"] == str(ROOT / "data" / "eurostat_es.json")
    assert resultados[1].payload["registros_sin_url_primaria"] == 2
    assert resultados[2].status == "SIMULACION_DRY_RUN"


def test_qaoa_nodos_coinciden_con_proyectos_csv():
    pytest.importorskip("scipy")
    np = pytest.importorskip("numpy")
    q = _cargar("qaoa_simulador_ano1.py")
    with (ROOT / "proyectos.csv").open(encoding="utf-8-sig", newline="") as f:
        filas = {r["Proyecto"]: (float(r["Latitud"]), float(r["Longitud"])) for r in csv.DictReader(f)}
    for nombre, lat, lon in q.NODOS:
        clave = nombre.replace("H2", "H₂")
        assert clave in filas, nombre
        assert filas[clave] == (lat, lon), nombre
    assert q.haversine_km(40.0, -3.0, 40.0, -3.0) == 0
    w = q.build_weight_matrix(q.NODOS)
    assert np.allclose(w, w.T) and w.max() == pytest.approx(1.0)
    estado = q.qaoa_statevector(0.7, 0.3, w)
    assert math.isclose(float(np.sum(np.abs(estado) ** 2)), 1.0, rel_tol=1e-9)


def test_qaoa_demo_ejecuta(capsys):
    pytest.importorskip("scipy")
    q = _cargar("qaoa_simulador_ano1.py")
    q.run_demo()
    salida = capsys.readouterr().out
    assert "SIMULADOR CLÁSICO QAOA" in salida and salida.count("Corredor") >= 4
