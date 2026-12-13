"""Client indépendant utilisant le package ``traffic-simulator-raidthabet``.

Ce script ne dépend pas du code source du projet : il importe uniquement le
package installé depuis TestPyPI. Il charge un réseau, ajoute des véhicules,
lance une simulation et affiche un bilan.

Exécution :
    python client.py
"""

from traffic_simulator import Route, Simulateur, Vehicule, exporter_statistiques


def ajouter_route_et_vehicules(simulateur):
    """Ajoute une route et trois véhicules au réseau du simulateur.

    Args:
        simulateur: Instance de :class:`traffic_simulator.Simulateur`.

    Returns:
        La route créée.
    """
    route = Route(nom="D4", longueur=8.0, limite_vitesse=70)
    for indice in range(3):
        vehicule = Vehicule(
            position=float(indice),
            vitesse=45.0 + indice * 2,
            route_actuelle=route,
            identifiant=f"CLIENT-{indice + 1}",
        )
        route.ajouter_vehicule(vehicule)
    simulateur.reseau.ajouter_route(route)
    return route


def afficher_bilan(statistiques):
    """Affiche le bilan du dernier tour de simulation.

    Args:
        statistiques: Liste des statistiques produite par le simulateur.
    """
    dernier = statistiques[-1]
    print(f"Tours simulés    : {len(statistiques)}")
    print(f"Vitesse moyenne  : {dernier['vitesse_moyenne']:.2f} km/h")
    print(f"Véhicules actifs : {dernier['vehicules_actifs']}")
    print(f"Routes congestionnées : {dernier['routes_congestionnees']}")
    for zone in dernier["zones_congestion"]:
        print(f"  - {zone['route']}: {zone['vitesse_moyenne']:.2f} km/h")


def main():
    """Charge le réseau, ajoute des véhicules, simule et exporte le résultat."""
    simulateur = Simulateur("data/config_reseau.json")
    print("Réseau chargé :", ", ".join(route.nom for route in simulateur.reseau.routes))
    print("Véhicules initiaux :", len(simulateur.vehicules))

    route = ajouter_route_et_vehicules(simulateur)
    print(f"Route ajoutée : {route.nom} ({route.longueur} km, {route.limite_vitesse} km/h)")
    print("Véhicules ajoutés :", len(route.vehicules))

    statistiques = simulateur.lancer_simulation(n_tours=30, delta_t=1)
    afficher_bilan(statistiques)

    chemin = exporter_statistiques(statistiques, "resultats_client.json")
    print("Résultats exportés :", chemin)


if __name__ == "__main__":
    main()
