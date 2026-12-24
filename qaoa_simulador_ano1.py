# -*- coding: utf-8 -*-
"""
Prototipo Año 1 (Modo Simulador Clásico) — Petición MITECO 03 (Programa Cuántico)
=================================================================================
Demostración reproducible de un algoritmo QAOA (p=1) simulado clásicamente sobre
4 nodos reales del catálogo `proyectos.csv` para particionar un corredor logístico
de vectores energéticos renovables (Max-Cut ponderado por distancia Haversine).

AVISO DE RIGOR CIENTÍFICO:
- Ejecución 100 % en simulador clásico (NumPy + SciPy).
- NO está conectado a ningún procesador cuántico real (QPU).
- Parámetros de hardware físico real (qubits lógicos, tasa de error, coherencia): [NO_CONFIRMADO].
"""

from __future__ import annotations

import math
import numpy as np
from scipy.optimize import minimize

# 4 nodos reales extraídos de proyectos.csv (coordenadas WGS84)
NODOS = [
    ("Moeve Huelva (Biocombustibles y H2)", 37.2614, -6.9447),
    ("Valle Andaluz del Hidrógeno (San Roque)", 36.1814, -5.3853),
    ("BP Castellón (e-Metanol y H2 verde)", 39.9864, -0.0513),
    ("Petronor Muskiz (H2 y Descarbonización)", 43.3211, -3.1119),
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_weight_matrix(nodos: list[tuple[str, float, float]]) -> np.ndarray:
    n = len(nodos)
    w = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            dist = haversine_km(nodos[i][1], nodos[i][2], nodos[j][1], nodos[j][2])
            w[i, j] = w[j, i] = dist
    # Normalizar pesos a [0, 1] para estabilidad numérica de ángulos QAOA
    max_w = w.max()
    return w / max_w if max_w > 0 else w


def cut_value(bitstring: int, w: np.ndarray) -> float:
    n = w.shape[0]
    bits = [(bitstring >> i) & 1 for i in range(n)]
    total = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            if bits[i] != bits[j]:
                total += w[i, j]
    return total


def qaoa_statevector(gamma: float, beta: float, w: np.ndarray) -> np.ndarray:
    n = w.shape[0]
    dim = 1 << n
    # Estado inicial |+>^n
    state = np.ones(dim, dtype=complex) / math.sqrt(dim)

    # Operador de coste U_C(gamma) diagonal en base computacional
    cost_diag = np.array([cut_value(x, w) for x in range(dim)])
    state = state * np.exp(-1j * gamma * cost_diag)

    # Operador mezclador U_B(beta) = prod_i exp(-i * beta * X_i)
    c, s = math.cos(beta), -1j * math.sin(beta)
    for qubit in range(n):
        step = 1 << qubit
        for start in range(0, dim, 2 * step):
            for idx in range(start, start + step):
                a = state[idx]
                b = state[idx + step]
                state[idx] = c * a + s * b
                state[idx + step] = s * a + c * b
    return state


def run_demo() -> None:
    print("=" * 72)
    print("PROTOTIPO AÑO 1 — SIMULADOR CLÁSICO QAOA (p=1) | SIN HARDWARE QPU REAL")
    print("=" * 72)

    w_norm = build_weight_matrix(NODOS)
    n = len(NODOS)
    dim = 1 << n
    cuts = np.array([cut_value(x, w_norm) for x in range(dim)])

    def objective(params: np.ndarray) -> float:
        gamma, beta = params
        psi = qaoa_statevector(gamma, beta, w_norm)
        probs = np.abs(psi) ** 2
        return -float(np.dot(probs, cuts))

    res = minimize(objective, x0=np.array([0.8, 0.4]), method="COBYLA")
    psi_opt = qaoa_statevector(res.x[0], res.x[1], w_norm)
    probs = np.abs(psi_opt) ** 2

    best_qaoa_idx = int(np.argmax(probs))
    best_classical_idx = int(np.argmax(cuts))

    print(f"Ángulos óptimos (gamma, beta): ({res.x[0]:.4f}, {res.x[1]:.4f})")
    print(f"Valor esperado QAOA (normalizado): {-res.fun:.4f} / Máximo clásico: {cuts[best_classical_idx]:.4f}")
    print("\nPartición logística más probable:")
    for i, (nombre, _, _) in enumerate(NODOS):
        grupo = "Corredor A" if ((best_qaoa_idx >> i) & 1) == 0 else "Corredor B"
        print(f"  - {nombre}: {grupo}")
    print(f"\nProbabilidad del estado óptimo en simulador: {probs[best_qaoa_idx]*100:.2f} %")


if __name__ == "__main__":
    run_demo()
