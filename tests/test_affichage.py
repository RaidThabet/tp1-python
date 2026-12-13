"""Tests unitaires de :func:`out.affichage.afficher_statistiques`."""

from traffic_simulator.out.affichage import afficher_statistiques


def test_affichage_sans_statistiques(capsys):
    afficher_statistiques([])

    assert capsys.readouterr().out.strip() == "Aucune statistique disponible."


def test_affichage_genere_le_graphique_et_le_resume(monkeypatch, capsys):
    sauvegardes = []
    monkeypatch.setattr("traffic_simulator.out.affichage.plt.savefig", lambda chemin, dpi=None: sauvegardes.append(chemin))
    monkeypatch.setattr("traffic_simulator.out.affichage.plt.close", lambda: None)

    statistiques = [
        {
            "tour": 1,
            "vitesse_moyenne": 40.0,
            "vitesse_min": 20.0,
            "vitesse_max": 60.0,
            "zones_congestion": [],
            "routes_congestionnees": 0,
            "vehicules_actifs": 5,
        },
        {
            "tour": 2,
            "vitesse_moyenne": 35.0,
            "vitesse_min": 18.0,
            "vitesse_max": 55.0,
            "zones_congestion": [{"route": "A1", "vitesse_moyenne": 30.0}],
            "routes_congestionnees": 1,
            "vehicules_actifs": 4,
        },
    ]

    afficher_statistiques(statistiques)

    assert len(sauvegardes) == 1
    assert sauvegardes[0].name == "statistiques.png"
    sortie = capsys.readouterr().out
    assert "Simulation terminée: 2 tours calculés." in sortie
    assert "Tour final: 2, vitesse moyenne: 35.00 km/h" in sortie
    assert "Véhicules actifs: 4" in sortie
    assert "  - A1: 30.00 km/h" in sortie


def test_affichage_sans_congestion(monkeypatch, capsys):
    monkeypatch.setattr("traffic_simulator.out.affichage.plt.savefig", lambda *args, **kwargs: None)
    monkeypatch.setattr("traffic_simulator.out.affichage.plt.close", lambda: None)

    statistiques = [
        {
            "tour": 1,
            "vitesse_moyenne": 40.0,
            "vitesse_min": 20.0,
            "vitesse_max": 60.0,
            "zones_congestion": [],
            "routes_congestionnees": 0,
            "vehicules_actifs": 5,
        }
    ]

    afficher_statistiques(statistiques)

    assert "Aucune zone de congestion détectée." in capsys.readouterr().out
