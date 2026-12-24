#!/usr/bin/env python3
"""
Auditor de criterios de evidencia científica y trazabilidad del repositorio.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

VALID_EVIDENCE_LEVELS = {"HECHO", "MODELO", "HIPOTESIS", "NO_CONFIRMADO"}
REQUIRED_PARAM_COLUMNS = [
    "variable",
    "simbolo_latex",
    "unidad_si_o_adim",
    "estado_evidencia",
    "valor_o_rango_simbolico",
    "notas",
]
FORBIDDEN_TEMP_SUFFIXES = {".tmp", ".temp", ".bak", ".swp", ".swo", ".log", ".orig"}


def audit_parametros_csv(csv_path: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not csv_path.is_file():
        return False, [f"No se encontró '{csv_path}'."]

    df = pd.read_csv(csv_path, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()

    missing = [c for c in REQUIRED_PARAM_COLUMNS if c not in df.columns]
    if missing:
        return False, [f"Faltan columnas obligatorias en {csv_path.name}: {missing}"]

    if df.empty:
        return False, [f"El archivo '{csv_path.name}' está vacío."]

    seen_vars: set[str] = set()
    for idx, row in df.iterrows():
        line_num = idx + 2
        var_name = str(row["variable"]).strip()
        if not var_name or var_name.lower() == "nan":
            errors.append(f"Línea {line_num}: 'variable' vacía.")
        elif var_name in seen_vars:
            errors.append(f"Línea {line_num}: variable duplicada '{var_name}'.")
        seen_vars.add(var_name)

        unit = str(row["unidad_si_o_adim"]).strip()
        if not unit or unit.lower() == "nan":
            errors.append(f"Línea {line_num} ({var_name}): falta unidad SI o adimensional ('1').")

        ev_level = str(row["estado_evidencia"]).strip().upper()
        if ev_level not in VALID_EVIDENCE_LEVELS:
            errors.append(
                f"Línea {line_num} ({var_name}): estado_evidencia '{ev_level}' inválido. "
                f"Permitidos: {sorted(VALID_EVIDENCE_LEVELS)}."
            )

        val_sym = str(row["valor_o_rango_simbolico"]).strip()
        if ev_level == "NO_CONFIRMADO" and val_sym != "NO_CONFIRMADO":
            errors.append(
                f"Línea {line_num} ({var_name}): marcado como NO_CONFIRMADO pero tiene valor '{val_sym}'. "
                "No se permiten cifras fabricadas."
            )
        if ev_level in {"MODELO", "HIPOTESIS"} and not val_sym:
            errors.append(f"Línea {line_num} ({var_name}): debe indicar 'simbolico' o rango ilustrativo.")

    return len(errors) == 0, errors


def audit_prototype_disclaimers(base_dir: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []

    qaoa_path = base_dir / "qaoa_simulador_ano1.py"
    if qaoa_path.is_file():
        text = qaoa_path.read_text(encoding="utf-8")
        if "NO_CONFIRMADO" not in text or "SIN HARDWARE QPU REAL" not in text:
            errors.append(
                "qaoa_simulador_ano1.py debe declarar explícitamente modo simulador clásico y NO_CONFIRMADO."
            )

    lora_path = base_dir / "lora_agscore_pipeline.py"
    if lora_path.is_file():
        text = lora_path.read_text(encoding="utf-8")
        if "dry_run" not in text:
            errors.append("lora_agscore_pipeline.py debe incluir el modo seguro dry_run.")

    return len(errors) == 0, errors


def audit_repo_cleanliness(base_dir: Path) -> tuple[bool, list[str]]:
    dirty = [
        p.name
        for p in base_dir.iterdir()
        if p.is_file() and p.suffix.lower() in FORBIDDEN_TEMP_SUFFIXES
    ]
    if dirty:
        return False, [f"Archivos temporales detectados en raíz: {dirty}"]
    return True, []


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    print("==================================================")
    print("   AUDITORÍA DE EVIDENCIA CIENTÍFICA Y UNIDADES   ")
    print("==================================================\n")

    ok_params, err_params = audit_parametros_csv(base_dir / "parametros_simbolicos.csv")
    ok_proto, err_proto = audit_prototype_disclaimers(base_dir)
    ok_clean, err_clean = audit_repo_cleanliness(base_dir)

    all_errors = err_params + err_proto + err_clean
    if all_errors:
        print("VEREDICTO: BLOCK")
        for err in all_errors:
            print(f"  - [BLOQUEAR] {err}")
        sys.exit(1)

    df = pd.read_csv(base_dir / "parametros_simbolicos.csv", encoding="utf-8-sig")
    counts = df["estado_evidencia"].value_counts().to_dict()
    print(f"VEREDICTO: PASS ({len(df)} variables auditadas: {counts})")
    sys.exit(0)


if __name__ == "__main__":
    main()