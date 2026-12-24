import pytest

import eurostat_es as e
from eurostat_es.pendientes import DatoPendiente, cargar


def test_cached_real_data():
    d = e.leer()
    assert "2024" in d["series"]["petroleo_gae_ktep"]["valores"]
    c = e.cuota_petroleo(d, "2024")
    assert 0.3 < c < 0.7


def test_trajectory():
    t = e.trayectoria(e.leer(), "2024", 2050, 0.0)
    assert t["2050"] == 0 and t["2024"] > t["2037"] > 0


def test_pending():
    with pytest.raises(DatoPendiente, match="anio_objetivo"):
        e.run(cargar())


def test_anio_entero_equivale_a_texto():
    d = e.leer()
    assert e.cuota_petroleo(d, 2024) == e.cuota_petroleo(d, "2024")
    assert e.trayectoria(d, 2024, 2050, 0.0) == e.trayectoria(d, "2024", "2050", 0.0)


def test_casos_limite_trayectoria():
    d = e.leer()
    with pytest.raises(ValueError, match="posterior"):
        e.trayectoria(d, "2024", 2024, 0.5)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        e.trayectoria(d, "2024", 2050, 1.5)
    with pytest.raises(ValueError, match="entre 0 y 1"):
        e.trayectoria(d, "2024", 2050, -0.1)
    t = e.trayectoria(d, "2024", 2050, "0.5")
    assert t["2050"] == pytest.approx(t["2024"] * 0.5)


def test_descargar_y_leer_con_fichero_temporal(tmp_path, monkeypatch):
    import io
    import json

    respuesta = {
        "updated": "prueba",
        "dimension": {"time": {"category": {"index": {"2023": 0, "2024": 1}}}},
        "value": {"0": 1.0, "1": 2.0},
    }

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.close()
            return False

    monkeypatch.setattr(e.urllib.request, "urlopen", lambda *a, **k: Resp(json.dumps(respuesta).encode()))
    ruta = tmp_path / "cache" / "eurostat_es.json"
    out = e.descargar(ruta)
    assert out["series"]["petroleo_gae_ktep"]["valores"] == {"2023": 1.0, "2024": 2.0}
    assert e.leer(ruta) == out
