"""Tests des noyaux numériques et du moteur d'accélération sélectionné."""

import pytest

from traffic_simulator import performance
from traffic_simulator.performance import kernels

MOTEURS = [kernels]
if performance.moteur_actif() != "python":
    MOTEURS.append(performance)


@pytest.mark.parametrize("moteur", MOTEURS, ids=lambda moteur: moteur.__name__)
@pytest.mark.parametrize(
    ("limite", "onde", "freinage", "pression", "attendu"),
    [
        (80, 1.0, 0.0, 0.0, 80.0),
        (80, 0.5, 0.0, 0.0, 40.0),
        (50, 1.0, 0.0, 1.0, 10.0),
        (50, 0.01, 0.75, 1.0, 6.0),
    ],
)
def test_calculer_vitesse_cible(moteur, limite, onde, freinage, pression, attendu):
    assert moteur.calculer_vitesse_cible(limite, onde, freinage, pression) == pytest.approx(attendu)


@pytest.mark.parametrize("moteur", MOTEURS, ids=lambda moteur: moteur.__name__)
@pytest.mark.parametrize(
    ("position", "vitesse", "delta_t", "longueur", "attendu"),
    [
        (0.0, 60.0, 30.0, 100.0, (30.0, 30.0, False)),
        (10.0, 120.0, 60.0, 100.0, (100.0, 90.0, True)),
        (5.0, 0.0, 10.0, 100.0, (5.0, 0.0, False)),
        (0.0, -10.0, 10.0, 100.0, (0.0, 0.0, False)),
    ],
)
def test_calculer_nouvelle_position(moteur, position, vitesse, delta_t, longueur, attendu):
    assert moteur.calculer_nouvelle_position(position, vitesse, delta_t, longueur) == pytest.approx(attendu)


def test_moteur_actif_est_connu():
    assert performance.moteur_actif() in {"python", "numba", "cython"}
