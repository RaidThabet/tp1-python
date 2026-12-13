"""Analyseur de statistiques pour la simulation de trafic."""

from traffic_simulator.core.exceptions import CalculStatistiqueError, DonneesManquantesError


class Analyseur:
    """Regroupe les calculs statistiques sur les véhicules et le réseau."""

    def calc_vitesse_moyenne(self, vehicules):
        """Calcule la vitesse moyenne des véhicules actifs.

        Les véhicules ayant quitté le réseau (``route_actuelle`` valant
        ``None``) sont ignorés.

        Args:
            vehicules: Itérable de véhicules.

        Returns:
            La vitesse moyenne en km/h, ou ``0.0`` si aucun véhicule n'est actif.

        Raises:
            DonneesManquantesError: Si l'itérable est absent, ou si un véhicule
                n'expose pas les attributs ``route_actuelle`` et ``vitesse``,
                ou si sa vitesse n'est pas numérique.
            CalculStatistiqueError: Si la division par le nombre de véhicules
                actifs échoue.
        """
        if vehicules is None:
            raise DonneesManquantesError("La liste des véhicules est manquante.")

        try:
            liste_vehicules = list(vehicules)
        except TypeError as exc:
            raise DonneesManquantesError("Les véhicules doivent former un itérable.") from exc

        vehicules_actifs = []
        for vehicule in liste_vehicules:
            if not hasattr(vehicule, "route_actuelle") or not hasattr(vehicule, "vitesse"):
                raise DonneesManquantesError(
                    "Un véhicule doit exposer les attributs 'route_actuelle' et 'vitesse'."
                )
            if vehicule.route_actuelle is None:
                continue
            if not isinstance(vehicule.vitesse, (int, float)) or isinstance(vehicule.vitesse, bool):
                raise DonneesManquantesError("La vitesse d'un véhicule doit être numérique.")
            vehicules_actifs.append(vehicule)

        if not vehicules_actifs:
            return 0.0

        try:
            return sum(v.vitesse for v in vehicules_actifs) / len(vehicules_actifs)
        except ZeroDivisionError as exc:
            raise CalculStatistiqueError("Impossible de calculer la vitesse moyenne.") from exc

    def calc_zones_congestion(self, reseau):
        """Retourne les routes dont la vitesse moyenne est inférieure au seuil critique.

        Le seuil critique correspond à 60 % de la limite de vitesse de la route.

        Args:
            reseau: Réseau routier exposant un attribut ``routes``.

        Returns:
            Liste de dictionnaires décrivant chaque route congestionnée, avec
            son nom, sa vitesse moyenne, son seuil et son nombre de véhicules.

        Raises:
            DonneesManquantesError: Si une route ou un véhicule ne contient pas
                les données nécessaires au calcul.
            CalculStatistiqueError: Si une division par zéro survient pendant
                le calcul.
        """
        zones = []
        for route in getattr(reseau, "routes", []):
            if not hasattr(route, "vehicules") or not hasattr(route, "limite_vitesse") or not hasattr(route, "nom"):
                raise DonneesManquantesError(
                    "Une route doit exposer les attributs 'vehicules', 'limite_vitesse' et 'nom'."
                )
            if not route.vehicules:
                continue

            try:
                vitesses = []
                for vehicule in route.vehicules:
                    if not hasattr(vehicule, "vitesse"):
                        raise DonneesManquantesError("Un véhicule doit exposer l'attribut 'vitesse'.")
                    if not isinstance(vehicule.vitesse, (int, float)) or isinstance(vehicule.vitesse, bool):
                        raise DonneesManquantesError("La vitesse d'un véhicule doit être numérique.")
                    vitesses.append(vehicule.vitesse)

                vitesse_moyenne = sum(vitesses) / len(vitesses)
                seuil = route.limite_vitesse * 0.6
            except ZeroDivisionError as exc:
                raise CalculStatistiqueError(
                    f"Impossible de calculer la congestion de la route {route.nom}."
                ) from exc

            if vitesse_moyenne < seuil:
                zones.append({
                    "route": route.nom,
                    "vitesse_moyenne": vitesse_moyenne,
                    "seuil_congestion": seuil,
                    "nb_vehicules": len(route.vehicules),
                })
        return zones

    def calc_temps_parcours(self, vehicule):
        """Calcule le temps de parcours restant en minutes pour un véhicule.

        Args:
            vehicule: Véhicule analysé.

        Returns:
            Le temps restant en minutes, ou ``0.0`` si le véhicule n'a pas de
            route ou si la route a une longueur nulle.

        Raises:
            DonneesManquantesError: Si le véhicule ou la route ne contient pas
                les données nécessaires au calcul.
            CalculStatistiqueError: Si une division par zéro survient pendant
                le calcul.
        """
        if vehicule is None:
            raise DonneesManquantesError("Le véhicule est manquant.")

        route = getattr(vehicule, "route_actuelle", None)
        if route is None:
            return 0.0

        if not hasattr(vehicule, "position") or not hasattr(vehicule, "vitesse"):
            raise DonneesManquantesError("Le véhicule doit exposer 'position' et 'vitesse'.")
        if not hasattr(route, "longueur"):
            raise DonneesManquantesError("La route doit exposer l'attribut 'longueur'.")
        if not isinstance(vehicule.position, (int, float)) or isinstance(vehicule.position, bool):
            raise DonneesManquantesError("La position du véhicule doit être numérique.")
        if not isinstance(vehicule.vitesse, (int, float)) or isinstance(vehicule.vitesse, bool):
            raise DonneesManquantesError("La vitesse du véhicule doit être numérique.")
        if not isinstance(route.longueur, (int, float)) or isinstance(route.longueur, bool):
            raise DonneesManquantesError("La longueur de la route doit être numérique.")

        if route.longueur <= 0:
            return 0.0

        distance_restante = max(route.longueur - vehicule.position, 0)
        try:
            vitesse = max(vehicule.vitesse, 0.01)
            return (distance_restante / vitesse) * 60
        except ZeroDivisionError as exc:
            raise CalculStatistiqueError("Impossible de calculer le temps de parcours.") from exc
