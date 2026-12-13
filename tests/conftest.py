"""Configuration pytest commune aux tests.

Fournit les fixtures de base utilisées par les tests.
"""

import pytest

from traffic_simulator.models.route import Route
from traffic_simulator.models.vehicule import Vehicule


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
