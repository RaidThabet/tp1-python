"""Profilage cProfile de la simulation.

Usage :
    python scripts/profile_simulation.py
"""

import cProfile
import pstats
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1] / "src"
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from traffic_simulator.core.simulateur import Simulateur  # noqa: E402


def main():
    """Profile une simulation de 120 tours et affiche les fonctions les plus coûteuses."""
    fichier_profil = RACINE / "profil_simulation.prof"
    profileur = cProfile.Profile()
    profileur.enable()
    Simulateur().lancer_simulation(n_tours=120, delta_t=1)
    profileur.disable()
    profileur.dump_stats(str(fichier_profil))

    stats = pstats.Stats(profileur)
    stats.sort_stats("cumulative").print_stats(25)
    print(f"\nProfil enregistré : {fichier_profil}")


if __name__ == "__main__":
    main()
