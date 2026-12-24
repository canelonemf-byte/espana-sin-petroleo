"""Smoke test de la app Streamlit: ejecuta todas las secciones y falla si hay excepciones.

Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España (ORCID 0000-0001-8601-1963),
con asistencia de IA. Licencia MIT.
"""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app_estrategia.py"


def main() -> int:
    at = AppTest.from_file(str(APP), default_timeout=120)
    at.run()
    fallos = []
    opciones = list(at.sidebar.radio[0].options)
    for opt in opciones:
        at.sidebar.radio[0].set_value(opt).run()
        errores = [str(e.value) for e in at.exception]
        print(f"{opt}: {'OK' if not errores else 'ERROR ' + ' | '.join(errores)}")
        if errores:
            fallos.append(opt)
    print(f"secciones: {len(opciones)}")
    at.sidebar.radio[0].set_value("🗺️ Mapa Interactivo").run()
    n_proy = len(at.dataframe[0].value) if at.dataframe else 0
    print(f"proyectos en el mapa: {n_proy}")
    if n_proy == 0:
        fallos.append("mapa sin proyectos")
    at.sidebar.radio[0].set_value("📑 Documentación Técnica").run()
    filas = len(at.dataframe[0].value) if at.dataframe else 0
    print(f"inventario documental: {filas} filas")
    if filas == 0:
        fallos.append("inventario vacío")
    print("SMOKE_APP:", "FAIL" if fallos else "PASS")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
