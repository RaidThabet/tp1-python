"""Tests utilisant les fixtures communes définies dans ``conftest.py``."""

import pytest


def test_route_valide_fixture(route_valide):
    assert route_valide.nom == "A1"
    assert route_valide.longueur == 12
    assert route_valide.limite_vitesse == 80
    assert route_valide.vehicules == []


def test_vehicule_valide_fixture(vehicule_valide, route_valide):
    assert vehicule_valide.identifiant == "V1"
    assert vehicule_valide.position == 0.5
    assert vehicule_valide.vitesse == 40
    assert vehicule_valide.route_actuelle is route_valide
    assert vehicule_valide in route_valide.vehicules


def test_deplacement_avec_les_fixtures(vehicule_valide):
    distance = vehicule_valide.avancer(delta_t=15)

    assert distance == pytest.approx(10.0)
    assert vehicule_valide.position == pytest.approx(10.5)
