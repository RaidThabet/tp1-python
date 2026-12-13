"""Tests paramétrés de la création d'une route.

Cinq cas sont couverts : deux cas normaux, un cas limite et deux cas invalides.
"""

import pytest

from traffic_simulator.models.route import Route


@pytest.mark.parametrize(
    ("nom", "longueur", "limite_vitesse", "attendu"),
    [
        ("A1", 10, 80, (10, 80)),
        ("B2", 5, 50, (5, 50)),
        ("Limite", 0, 0, (0, 0)),
        ("LongueurNegative", -1, 80, ValueError),
        ("LimiteNegative", 10, -1, ValueError),
    ],
)
def test_creation_route_parametree(nom, longueur, limite_vitesse, attendu):
    if isinstance(attendu, type) and issubclass(attendu, Exception):
        with pytest.raises(attendu):
            Route(nom, longueur, limite_vitesse)
        return

    route = Route(nom, longueur, limite_vitesse)

    assert (route.longueur, route.limite_vitesse) == attendu
