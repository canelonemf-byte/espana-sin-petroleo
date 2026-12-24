#!/usr/bin/env python3
"""
Script de validación técnica y de calidad de datos para el proyecto:
"España: Transición Energética y Descarbonización"
"""

import os
import py_compile
import sys
import unittest
from datetime import datetime
from urllib.parse import urlparse

import pandas as pd

REQUIRED_COLUMNS = [
    "Proyecto",
    "Latitud",
    "Longitud",
    "Tecnología",
    "Capacidad",
    "Inversión_MEUR",
    "Estado",
    "Fuente",
    "Fecha_consulta",
]

LAT_MIN, LAT_MAX = 27.0, 44.0
LON_MIN, LON_MAX = -19.0, 5.0

FORBIDDEN_GENERIC_SOURCES = {
    "dossier españa sin petróleo",
    "dossier espana sin petroleo",
    "sin fuente",
    "pendiente",
    "n.d.",
    "nd",
    "tbd",
}


def validate_source_reference(source_val: str) -> tuple[bool, str]:
    val = source_val.strip()
    val_lower = val.lower()

    if not val or val_lower == "nan":
        return False, "El campo 'Fuente' no puede estar vacío."

    if val_lower in FORBIDDEN_GENERIC_SOURCES:
        return (
            False,
            f"Fuente genérica no permitida ('{val}'). Debe ser una URL pública o 'Propuesta ciudadana ...'.",
        )

    if val_lower.startswith(("https://", "http://")):
        parsed = urlparse(val)
        if not parsed.netloc or "." not in parsed.netloc:
            return False, f"La URL en 'Fuente' no tiene un dominio válido: '{val}'."
        return True, ""

    if val_lower.startswith("propuesta ciudadana"):
        return True, ""

    return (
        False,
        f"Formato de 'Fuente' no válido ('{val}'). Debe empezar por 'https://', 'http://' o 'Propuesta ciudadana'.",
    )


def validate_app_syntax(app_path: str) -> bool:
    print(f"Comprobando sintaxis Python de '{app_path}'...")
    if not os.path.exists(app_path):
        print(f"  ERROR: Archivo no encontrado: {app_path}")
        return False
    try:
        py_compile.compile(app_path, doraise=True)
        print(f"  OK: Sintaxis de '{app_path}' correcta.")
        return True
    except py_compile.PyCompileError as e:
        print(f"  ERROR de sintaxis en '{app_path}': {e}")
        return False


def validate_csv_dataset(csv_path: str) -> bool:
    print(f"\nComprobando archivo de datos '{csv_path}'...")
    if not os.path.exists(csv_path):
        print(f"  ERROR: Archivo no encontrado: {csv_path}")
        return False

    try:
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
        df.columns = df.columns.str.strip()
    except Exception as e:
        print(f"  ERROR al leer el archivo CSV: {e}")
        return False

    errors = []
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        errors.append(f"Faltan las siguientes columnas obligatorias: {missing_cols}")

    if errors:
        for err in errors:
            print(f"  ERROR: {err}")
        return False

    if df.empty:
        errors.append("El dataset está vacío (0 registros).")

    seen_projects = set()

    for idx, row in df.iterrows():
        line_num = idx + 2

        for col in ["Proyecto", "Tecnología", "Capacidad", "Estado", "Fuente"]:
            val = str(row[col]).strip()
            if not val or val.lower() == "nan":
                errors.append(f"Línea {line_num}: El campo '{col}' no puede estar vacío.")

        proj_name = str(row["Proyecto"]).strip()
        if proj_name.lower() in seen_projects:
            errors.append(f"Línea {line_num}: Proyecto duplicado '{proj_name}'.")
        seen_projects.add(proj_name.lower())

        fuente_ok, fuente_err = validate_source_reference(str(row["Fuente"]))
        if not fuente_ok:
            errors.append(f"Línea {line_num}: {fuente_err}")

        try:
            lat = float(row["Latitud"])
            if not (LAT_MIN <= lat <= LAT_MAX):
                errors.append(
                    f"Línea {line_num}: Latitud {lat} fuera del rango válido para España [{LAT_MIN}, {LAT_MAX}]."
                )
        except ValueError:
            errors.append(f"Línea {line_num}: Latitud '{row['Latitud']}' no es un número válido.")

        try:
            lon = float(row["Longitud"])
            if not (LON_MIN <= lon <= LON_MAX):
                errors.append(
                    f"Línea {line_num}: Longitud {lon} fuera del rango válido para España [{LON_MIN}, {LON_MAX}]."
                )
        except ValueError:
            errors.append(f"Línea {line_num}: Longitud '{row['Longitud']}' no es un número válido.")

        try:
            inv = float(row["Inversión_MEUR"])
            if inv < 0:
                errors.append(f"Línea {line_num}: Inversión_MEUR {inv} no puede ser negativa.")
        except ValueError:
            errors.append(f"Línea {line_num}: Inversión_MEUR '{row['Inversión_MEUR']}' no es un número válido.")

        fecha_str = str(row["Fecha_consulta"]).strip()
        try:
            datetime.strptime(fecha_str, "%Y-%m-%d")
        except ValueError:
            errors.append(f"Línea {line_num}: Fecha_consulta '{fecha_str}' debe tener formato ISO YYYY-MM-DD.")

    if errors:
        print(f"  ERROR: Se encontraron {len(errors)} errores en la validación del CSV:")
        for err in errors:
            print(f"     - {err}")
        return False

    print(f"  OK: Dataset validado correctamente ({len(df)} registros procesados sin errores).")
    return True


def run_unit_tests() -> bool:
    print("\nEjecutando batería de pruebas unitarias (unittest)...")
    loader = unittest.TestLoader()
    start_dir = os.path.dirname(os.path.abspath(__file__))
    suite = loader.discover(start_dir=start_dir, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("  OK: Todas las pruebas unitarias pasaron con éxito.")
        return True
    print(f"  ERROR: Fallaron {len(result.failures) + len(result.errors)} pruebas unitarias.")
    return False


def find_first_existing(paths: list[str]) -> str:
    for p in paths:
        if os.path.exists(p):
            return p
    return paths[0]


def main() -> None:
    print("==================================================")
    print("   SUITE DE VALIDACIÓN Y CONTROL DE CALIDAD CI/CD ")
    print("==================================================\n")

    app_path = find_first_existing(["app_estrategia.py", "app.py"])
    app_ok = validate_app_syntax(app_path)

    csv_path = find_first_existing(["proyectos.csv", "data/proyectos.csv"])
    csv_ok = validate_csv_dataset(csv_path)

    tests_ok = run_unit_tests()

    print("\n--------------------------------------------------")
    if app_ok and csv_ok and tests_ok:
        print("TODAS LAS VALIDACIONES HAN PASADO CON ÉXITO.")
        print("--------------------------------------------------")
        sys.exit(0)
    else:
        print("SE ENCONTRARON ERRORES DE INTEGRIDAD O SINTAXIS.")
        print("--------------------------------------------------")
        sys.exit(1)


if __name__ == "__main__":
    main()