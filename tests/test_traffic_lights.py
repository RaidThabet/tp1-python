"""Tests des feux de circulation et de leur intégration au simulateur."""

import json

import pytest

from traffic_simulator.core.exceptions import ConfigurationInvalideError
from traffic_simulator.core.simulateur import Simulateur
from traffic_simulator.models.route import Route
from traffic_simulator.models.traffic_lights import GREEN, ORANGE, RED, TrafficLight
from traffic_simulator.models.vehicule import Vehicule


@pytest.fixture
def feu():
    """Feu rouge de 2 s, vert de 3 s et orange de 1 s."""
    return TrafficLight("F1", red_duration=2, green_duration=3, orange_duration=1)


def test_creation_avec_parametres_valides():
    feu = TrafficLight("F1", red_duration=30, green_duration=25, orange_duration=5)

    assert feu.light_id == "F1"
    assert feu.state == RED
    assert feu.red_duration == 30
    assert feu.green_duration == 25
    assert feu.orange_duration == 5
    assert feu.timer == 0
    assert feu.get_state() == RED


@pytest.mark.parametrize(
    ("rouge", "vert", "orange", "exception"),
    [
        (0, 25, 5, ValueError),
        (-1, 25, 5, ValueError),
        (30, 0, 5, ValueError),
        (30, -2, 5, ValueError),
        (30, 25, 0, ValueError),
        (30, 25, -3, ValueError),
        ("30", 25, 5, TypeError),
    ],
)
def test_rejette_les_durees_invalides(rouge, vert, orange, exception):
    with pytest.raises(exception):
        TrafficLight("F1", red_duration=rouge, green_duration=vert, orange_duration=orange)


def test_rejette_un_etat_inconnu():
    with pytest.raises(ValueError):
        TrafficLight("F1", red_duration=2, green_duration=3, orange_duration=1, state="BLUE")


@pytest.mark.parametrize(
    ("etat_initial", "etat_suivant"),
    [(RED, GREEN), (GREEN, ORANGE), (ORANGE, RED)],
)
def test_change_state_suit_le_cycle(etat_initial, etat_suivant):
    feu = TrafficLight(
        "F1", red_duration=2, green_duration=3, orange_duration=1, state=etat_initial
    )
    feu.timer = 1.5

    assert feu.change_state() == etat_suivant
    assert feu.get_state() == etat_suivant
    assert feu.timer == 0


@pytest.mark.parametrize(
    ("temps_ecoule", "etat_attendu"),
    [
        (1.9, RED),
        (2, GREEN),
        (5, ORANGE),
        (6, RED),
        (8, GREEN),
    ],
)
def test_update_change_automatiquement_d_etat(temps_ecoule, etat_attendu):
    feu = TrafficLight("F1", red_duration=2, green_duration=3, orange_duration=1)

    assert feu.update(temps_ecoule) == etat_attendu
    assert feu.get_state() == etat_attendu


def test_update_reinitialise_le_compteur_apres_transition(feu):
    feu.update(2)

    assert feu.state == GREEN
    assert feu.timer == 0


def test_update_refuse_un_temps_negatif(feu):
    with pytest.raises(ValueError):
        feu.update(-1)


def test_update_refuse_un_type_invalide(feu):
    with pytest.raises(TypeError):
        feu.update("1")


@pytest.mark.parametrize(
    ("etat", "passage"),
    [(RED, False), (ORANGE, False), (GREEN, True)],
)
def test_can_pass_selon_l_etat(etat, passage):
    feu = TrafficLight(
        "F1", red_duration=2, green_duration=3, orange_duration=1, state=etat
    )

    assert feu.can_pass() is passage


def test_reset_revient_a_l_etat_initial(feu):
    feu.update(2)
    feu.change_state()
    feu.timer = 1.2

    feu.reset()

    assert feu.state == RED
    assert feu.timer == 0


@pytest.mark.parametrize(
    ("etat", "position_attendue", "sortie"),
    [
        (RED, 5.0, False),
        (ORANGE, 5.0, False),
        (GREEN, 10.0, False),
    ],
)
def test_vehicule_respecte_le_feu(etat, position_attendue, sortie):
    feu = TrafficLight(
        "F1", red_duration=10, green_duration=10, orange_duration=2, state=etat
    )
    route = Route("A1", 100, 80, feu=feu, position_feu=5)
    vehicule = Vehicule(4.0, 60, route, "V1")

    vehicule.avancer(delta_t=6)

    assert vehicule.position == pytest.approx(position_attendue)
    assert (vehicule.route_actuelle is None) is sortie


def test_vehicule_arrete_ne_franchit_pas_le_feu_rouge():
    feu = TrafficLight("F1", red_duration=10, green_duration=10, orange_duration=2)
    route = Route("A1", 100, 80, feu=feu, position_feu=5)
    vehicule = Vehicule(5.0, 60, route, "V1")

    distance = vehicule.avancer(delta_t=10)

    assert distance == 0
    assert vehicule.position == 5.0


def test_vehicule_deja_apres_le_feu_n_est_pas_bloque():
    feu = TrafficLight("F1", red_duration=10, green_duration=10, orange_duration=2)
    route = Route("A1", 100, 80, feu=feu, position_feu=5)
    vehicule = Vehicule(6.0, 60, route, "V1")

    vehicule.avancer(delta_t=6)

    assert vehicule.position == pytest.approx(12.0)


def test_route_sans_feu_autorise_toujours_le_passage(route_valide):
    assert route_valide.autoriser_passage() is True


def test_route_avec_feu_rouge_refuse_le_passage():
    feu = TrafficLight("F1", red_duration=10, green_duration=10, orange_duration=2)
    route = Route("A1", 100, 80, feu=feu, position_feu=5)

    assert route.autoriser_passage() is False


def test_position_feu_hors_limites_refusee():
    with pytest.raises(ValueError):
        Route("A1", 10, 80, position_feu=12)


def test_associer_feu_a_une_route():
    route = Route("A1", 10, 80)
    feu = TrafficLight("F1", red_duration=10, green_duration=10, orange_duration=2)

    route.associer_feu(feu, position=4)

    assert route.feu is feu
    assert route.position_feu == 4


def _ecrire_configuration(tmp_path, etat_feu):
    configuration = {
        "routes": [
            {
                "nom": "X1",
                "longueur": 5,
                "limite_vitesse": 50,
                "feu": {
                    "light_id": "F1",
                    "position": 2,
                    "red_duration": 100,
                    "green_duration": 100,
                    "orange_duration": 5,
                    "state": etat_feu,
                },
                "vehicules": [{"identifiant": "V1", "position": 1.8, "vitesse": 50}],
            }
        ]
    }
    fichier = tmp_path / f"config_{etat_feu}.json"
    fichier.write_text(json.dumps(configuration), encoding="utf-8")
    return fichier


def test_simulateur_charge_le_feu_depuis_la_configuration(tmp_path):
    simulateur = Simulateur(str(_ecrire_configuration(tmp_path, RED)))

    route = simulateur.reseau.obtenir_route_par_nom("X1")
    assert route.feu is not None
    assert route.feu.light_id == "F1"
    assert route.feu.state == RED
    assert route.position_feu == 2
    assert route.autoriser_passage() is False


def test_simulateur_bloque_le_vehicule_au_feu_rouge(tmp_path):
    simulateur = Simulateur(str(_ecrire_configuration(tmp_path, RED)))

    simulateur.lancer_simulation(n_tours=3, delta_t=1)

    vehicule = simulateur.vehicules[0]
    assert vehicule.position == pytest.approx(2.0)
    assert simulateur.reseau.obtenir_route_par_nom("X1").feu.timer == 3


def test_simulateur_laisse_passer_au_feu_vert(tmp_path):
    simulateur = Simulateur(str(_ecrire_configuration(tmp_path, GREEN)))

    simulateur.lancer_simulation(n_tours=1, delta_t=1)

    assert simulateur.vehicules[0].position > 2


def test_simulation_met_a_jour_les_feux():
    simulateur = Simulateur()
    route = simulateur.reseau.obtenir_route_par_nom("A1")

    simulateur.lancer_simulation(n_tours=5, delta_t=1)

    assert route.feu is not None
    assert route.feu.timer == 5
    assert route.feu.state == RED


def test_configuration_avec_feu_invalide_refusee(tmp_path):
    configuration = {
        "routes": [
            {
                "nom": "X1",
                "longueur": 5,
                "limite_vitesse": 50,
                "feu": {"light_id": "F1", "red_duration": -1},
            }
        ]
    }
    fichier = tmp_path / "config.json"
    fichier.write_text(json.dumps(configuration), encoding="utf-8")

    with pytest.raises(ConfigurationInvalideError):
        Simulateur(str(fichier))
