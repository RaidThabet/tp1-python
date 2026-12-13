"""Comparaison des moteurs de calcul Python, Cython et Numba.

Usage :
    python scripts/benchmark_optimisations.py
"""

import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1] / "src"
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from traffic_simulator import performance  # noqa: E402
from traffic_simulator.performance import kernels as noyaux_python  # noqa: E402


def mesurer(fonction, iterations=200_000):
    """Retourne le temps d'exécution moyen d'une fonction en secondes."""
    debut = time.perf_counter()
    for _ in range(iterations):
        fonction(80.0, 0.85, 0.2, 0.4)
    return time.perf_counter() - debut


def main():
    """Compare le noyau Python pur au moteur actif et à Numba si disponible."""
    moteurs = [("python", noyaux_python)]

    if performance.moteur_actif() != "python":
        moteurs.append((performance.moteur_actif(), performance))

    try:
        from traffic_simulator.performance import kernels_numba
    except ImportError:
        pass
    else:
        moteurs.append(("numba", kernels_numba))

    temps_reference = None
    for nom, module in moteurs:
        temps = mesurer(module.calculer_vitesse_cible)
        if temps_reference is None:
            temps_reference = temps
        gain = temps_reference / temps if temps else 0.0
        print(f"{nom:8s} : {temps:.4f} s  (x{gain:.2f})")


if __name__ == "__main__":
    main()
