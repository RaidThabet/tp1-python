"""Modèle représentant un véhicule circulant sur une route."""

from traffic_simulator.core.exceptions import ParametreInvalideError, VehiculeInvalideError
from traffic_simulator.performance import calculer_nouvelle_position


class Vehicule:
    """Véhicule évoluant sur une route du réseau routier.

    Un véhicule possède une position (en kilomètres depuis le début de sa
    route), une vitesse (en km/h), une route actuelle et un identifiant unique.

    Attributes:
        position: Position courante sur la route, en kilomètres.
        vitesse: Vitesse courante du véhicule, en km/h.
        route_actuelle: Route sur laquelle circule le véhicule, ou ``None``
            lorsqu'il a quitté le réseau.
        identifiant: Identifiant unique du véhicule (par exemple ``"V1"``).
    """

    def __init__(self, position, vitesse, route_actuelle, identifiant):
        """Initialise un véhicule.

        Args:
            position: Position initiale sur la route, en kilomètres.
            vitesse: Vitesse initiale, en km/h.
            route_actuelle: Route sur laquelle le véhicule circule.
            identifiant: Identifiant unique du véhicule.
        """
        self.position = position
        self.vitesse = vitesse
        self.route_actuelle = route_actuelle
        self.identifiant = identifiant

    def avancer(self, delta_t=1):
        """Déplace le véhicule sur sa route actuelle en fonction de sa vitesse.

        Le véhicule est bloqué à l'extrémité de la route lorsqu'il la dépasse ;
        sa ``route_actuelle`` est alors mise à ``None``. Si la route possède un
        feu de circulation, le véhicule s'arrête à la position du feu tant que
        celui-ci n'autorise pas le passage (rouge ou orange).

        Args:
            delta_t: Durée écoulée depuis le dernier déplacement, en minutes.

        Returns:
            Distance réellement parcourue pendant ``delta_t``, en kilomètres.

        Raises:
            ParametreInvalideError: Si ``delta_t`` n'est pas un nombre positif
                ou nul.
            VehiculeInvalideError: Si la position ou la vitesse du véhicule
                est négative ou non numérique.
        """
        if not isinstance(delta_t, (int, float)) or isinstance(delta_t, bool) or delta_t < 0:
            raise ParametreInvalideError("delta_t doit être un nombre positif ou nul.")
        if not isinstance(self.position, (int, float)) or isinstance(self.position, bool) or self.position < 0:
            raise VehiculeInvalideError("La position du véhicule doit être positive ou nulle.")
        if not isinstance(self.vitesse, (int, float)) or isinstance(self.vitesse, bool) or self.vitesse < 0:
            raise VehiculeInvalideError("La vitesse du véhicule doit être positive ou nulle.")

        if self.route_actuelle is None:
            return 0.0

        limite_route = self.route_actuelle.longueur
        nouvelle_position, distance_km, sortie = calculer_nouvelle_position(
            self.position, self.vitesse, delta_t, limite_route
        )

        autoriser_passage = getattr(self.route_actuelle, "autoriser_passage", None)
        if autoriser_passage is not None and not autoriser_passage():
            position_feu = getattr(self.route_actuelle, "position_feu", None)
            if position_feu is not None and self.position <= position_feu < nouvelle_position:
                distance_parcourue = max(0.0, position_feu - self.position)
                self.position = position_feu
                return distance_parcourue

        if sortie:
            self.position = limite_route
            self.route_actuelle = None
            return distance_km

        self.position = nouvelle_position
        return distance_km

    def changer_de_route(self, nouvelle_route):
        """Fait passer le véhicule sur une nouvelle route.

        Args:
            nouvelle_route: Route de destination.

        Returns:
            La nouvelle route attribuée au véhicule.

        Raises:
            ParametreInvalideError: Si ``nouvelle_route`` est absente ou ne
                ressemble pas à une route.
        """
        if nouvelle_route is None or not hasattr(nouvelle_route, "longueur") or not hasattr(nouvelle_route, "vehicules"):
            raise ParametreInvalideError("La route de destination est invalide.")

        self.route_actuelle = nouvelle_route
        self.position = 0
        return nouvelle_route
