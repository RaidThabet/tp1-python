"""Tests de la gestion des exceptions et des erreurs personnalisées."""

import pytest

from traffic_simulator.core.analyseur import Analyseur
from traffic_simulator.core.exceptions import (
    CalculStatistiqueError,
    ConfigurationInvalideError,
    DonneesManquantesError,
    FichierConfigurationIntrouvableError,
    ParametreInvalideError,
    RoutePleineError,
    SimulateurError,
    VehiculeDejaPresentError,
    VehiculeInvalideError,
)
from traffic_simulator.core.simulateur import Simulateur
from traffic_simulator.models.route import Route
from traffic_simulator.models.vehicule import Vehicule


def test_exceptions_personnalisees_heritent_des_exceptions_natives():
    assert issubclass(VehiculeInvalideError, ValueError)
    assert issubclass(RoutePleineError, ValueError)
    assert issubclass(VehiculeDejaPresentError, ValueError)
    assert issubclass(FichierConfigurationIntrouvableError, FileNotFoundError)
    assert issubclass(ConfigurationInvalideError, ValueError)
    assert issubclass(DonneesManquantesError, ValueError)
    assert issubclass(CalculStatistiqueError, ZeroDivisionError)


def test_avancer_refuse_une_vitesse_negative():
    route = Route("A1", 10, 80)
    vehicule = Vehicule(0.0, -10, route, "V1")

    with pytest.raises(VehiculeInvalideError):
        vehicule.avancer(delta_t=1)


def test_avancer_refuse_une_position_negative():
    route = Route("A1", 10, 80)
    vehicule = Vehicule(-1.0, 40, route, "V1")

    with pytest.raises(VehiculeInvalideError):
        vehicule.avancer(delta_t=1)


def test_avancer_refuse_un_delta_t_invalide():
    route = Route("A1", 10, 80)
    vehicule = Vehicule(0.0, 40, route, "V1")

    with pytest.raises(ValueError):
        vehicule.avancer(delta_t=-1)

    with pytest.raises(ValueError):
        vehicule.avancer(delta_t="1")


def test_changer_de_route_refuse_une_route_absente():
    vehicule = Vehicule(0.0, 40, Route("A1", 10, 80), "V1")

    with pytest.raises(ParametreInvalideError):
        vehicule.changer_de_route(None)


def test_ajouter_vehicule_refuse_un_objet_invalide():
    route = Route("A1", 10, 80)

    with pytest.raises(ParametreInvalideError):
        route.ajouter_vehicule(object())


def test_ajouter_vehicule_refuse_un_doublon():
    route = Route("A1", 10, 80)
    vehicule = Vehicule(0.0, 40, route, "V1")
    route.ajouter_vehicule(vehicule)

    with pytest.raises(VehiculeDejaPresentError):
        route.ajouter_vehicule(vehicule)


def test_ajouter_vehicule_refuse_une_route_pleine():
    route = Route("A1", 10, 80, capacite=1)
    route.ajouter_vehicule(Vehicule(0.0, 40, route, "V1"))

    with pytest.raises(RoutePleineError):
        route.ajouter_vehicule(Vehicule(1.0, 40, route, "V2"))


def test_configuration_introuvable(tmp_path):
    with pytest.raises(FichierConfigurationIntrouvableError):
        Simulateur(str(tmp_path / "absent.json"))


def test_configuration_json_invalide(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text("{ ceci n'est pas du JSON", encoding="utf-8")

    with pytest.raises(ConfigurationInvalideError):
        Simulateur(str(fichier))


def test_configuration_non_objet(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text("[]", encoding="utf-8")

    with pytest.raises(ConfigurationInvalideError):
        Simulateur(str(fichier))


def test_configuration_avec_donnees_invalides(tmp_path):
    fichier = tmp_path / "config.json"
    fichier.write_text(
        '{"routes": [{"nom": "A1", "longueur": -1, "limite_vitesse": 80}]}',
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationInvalideError):
        Simulateur(str(fichier))


def test_configuration_illisible(tmp_path, monkeypatch):
    fichier = tmp_path / "config.json"
    fichier.write_text("{}", encoding="utf-8")

    def ouvrir_en_erreur(*args, **kwargs):
        raise OSError("lecture impossible")

    monkeypatch.setattr("pathlib.Path.open", ouvrir_en_erreur)

    with pytest.raises(ConfigurationInvalideError):
        Simulateur(str(fichier))


def test_route_refuse_une_capacite_invalide():
    with pytest.raises(ParametreInvalideError):
        Route("A1", 10, 80, capacite=-1)


def test_route_refuse_une_liste_initiale_trop_chargee():
    with pytest.raises(RoutePleineError):
        Route(
            "A1",
            10,
            80,
            vehicules=[Vehicule(0.0, 40, None, "V1"), Vehicule(1.0, 40, None, "V2")],
            capacite=1,
        )


def test_route_refuse_un_delta_t_invalide():
    with pytest.raises(ParametreInvalideError):
        Route("A1", 10, 80).mettre_a_jour_vehicules(delta_t=-1)


def test_route_retire_un_vehicule_invalide():
    route = Route("A1", 10, 80)
    vehicule = Vehicule(-1.0, 40, route, "V1")
    route.ajouter_vehicule(vehicule)

    restants = route.mettre_a_jour_vehicules(delta_t=0, tour=0)

    assert restants == []
    assert vehicule not in route.vehicules


def test_pression_reseau_sans_route():
    simulateur = Simulateur()
    simulateur.reseau.routes = []

    assert simulateur._pression_reseau() == 0.0


def test_injection_ignore_une_route_pleine():
    simulateur = Simulateur()
    simulateur.reseau.routes[0].capacite = 0
    avant = len(simulateur.vehicules)

    simulateur._injecter_vehicules(6)

    assert len(simulateur.vehicules) == avant


def test_simulation_convertit_une_division_par_zero(monkeypatch):
    simulateur = Simulateur()

    def division_par_zero(*args, **kwargs):
        raise ZeroDivisionError("simulée")

    monkeypatch.setattr(simulateur.analyseur, "calc_vitesse_moyenne", division_par_zero)

    with pytest.raises(CalculStatistiqueError):
        simulateur.lancer_simulation(n_tours=1)


def test_simulation_convertit_une_erreur_generique(monkeypatch):
    simulateur = Simulateur()

    def injection_en_erreur(tour):
        raise RuntimeError("erreur simulée")

    monkeypatch.setattr(simulateur, "_injecter_vehicules", injection_en_erreur)

    with pytest.raises(SimulateurError):
        simulateur.lancer_simulation(n_tours=1)


def test_vitesse_moyenne_refuse_un_objet_non_iterable():
    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_vitesse_moyenne(42)


def test_vitesse_moyenne_refuse_une_vitesse_non_numerique():
    vehicule = Vehicule(0.0, 40, Route("A1", 10, 80), "V1")
    vehicule.vitesse = "rapide"

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_vitesse_moyenne([vehicule])


def test_congestion_refuse_un_vehicule_sans_vitesse():
    class RouteFactice:
        nom = "A1"
        limite_vitesse = 80
        vehicules = [object()]

    class ReseauFactice:
        routes = [RouteFactice()]

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_zones_congestion(ReseauFactice())


def test_congestion_refuse_une_vitesse_non_numerique():
    class VehiculeFactice:
        vitesse = "rapide"

    class RouteFactice:
        nom = "A1"
        limite_vitesse = 80
        vehicules = [VehiculeFactice()]

    class ReseauFactice:
        routes = [RouteFactice()]

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_zones_congestion(ReseauFactice())


def test_temps_parcours_refuse_une_route_sans_longueur():
    class VehiculeFactice:
        position = 0.0
        vitesse = 40.0
        route_actuelle = object()

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_temps_parcours(VehiculeFactice())


def test_temps_parcours_refuse_une_vitesse_non_numerique():
    vehicule = Vehicule(0.0, 40.0, Route("A1", 10, 80), "V1")
    vehicule.vitesse = "rapide"

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_temps_parcours(vehicule)


def test_vitesse_moyenne_refuse_des_donnees_manquantes():
    analyseur = Analyseur()

    with pytest.raises(DonneesManquantesError):
        analyseur.calc_vitesse_moyenne(None)

    with pytest.raises(DonneesManquantesError):
        analyseur.calc_vitesse_moyenne([object()])


def test_congestion_refuse_des_donnees_manquantes():
    class RouteIncomplete:
        nom = "A1"

    class ReseauIncomplet:
        routes = [RouteIncomplete()]

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_zones_congestion(ReseauIncomplet())


def test_temps_parcours_refuse_des_donnees_manquantes():
    class VehiculeIncomplet:
        route_actuelle = Route("A1", 10, 80)

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_temps_parcours(VehiculeIncomplet())

    with pytest.raises(DonneesManquantesError):
        Analyseur().calc_temps_parcours(None)
