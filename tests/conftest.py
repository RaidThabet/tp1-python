"""Configuration pytest commune aux tests.

Ajoute la racine du projet au ``sys.path`` afin que les paquets ``models``,
``core`` et ``out`` soient importables quel que soit le répertoire courant.
Fournit aussi les fixtures de base utilisées par les tests.
"""

import sys
from pathlib import Path

import pytest

RACINE_PROJET = Path(__file__).resolve().parents[1]
if str(RACINE_PROJET) not in sys.path:
    sys.path.insert(0, str(RACINE_PROJET))

from models.route import Route  # noqa: E402
from models.vehicule import Vehicule  # noqa: E402


@pytest.fixture
def route_valide():
    """Crée une route valide de 12 km limitée à 80 km/h."""
    return Route("A1", 12, 80)


@pytest.fixture
def vehicule_valide(route_valide):
    """Crée un véhicule valide déjà rattaché à ``route_valide``."""
    vehicule = Vehicule(position=0.5, vitesse=40, route_actuelle=route_valide, identifiant="V1")
    route_valide.ajouter_vehicule(vehicule)
    return vehicule
