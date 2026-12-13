"""Modèle représentant une route et sa dynamique de circulation."""

import math

from traffic_simulator.core.exceptions import (
    ParametreInvalideError,
    RoutePleineError,
    VehiculeDejaPresentError,
    VehiculeInvalideError,
)
from traffic_simulator.performance import calculer_vitesse_cible


class Route:
    """Portion de route linéaire accueillant des véhicules.

    La route applique un modèle simplifié de suivi : chaque véhicule ajuste sa
    vitesse en fonction de l'espacement avec le véhicule précédent, de la
    densité de la route et de la pression globale du réseau.

    Attributes:
        nom: Nom de la route (par exemple ``"A1"``).
        longueur: Longueur de la route, en kilomètres.
        limite_vitesse: Vitesse maximale autorisée, en km/h.
        vehicules: Liste des véhicules actuellement présents sur la route.
        capacite: Nombre maximal de véhicules acceptés. Par défaut,
            ``max(8, longueur * 1.8)``.
        feu: Feu de circulation contrôlant l'accès à l'intersection, ou
            ``None`` si la route n'en possède pas.
        position_feu: Position du feu sur la route, en kilomètres.
    """

    def __init__(
        self,
        nom,
        longueur,
        limite_vitesse,
        vehicules=None,
        capacite=None,
        feu=None,
        position_feu=None,
    ):
        """Initialise une route.

        Args:
            nom: Nom de la route.
            longueur: Longueur de la route, en kilomètres.
            limite_vitesse: Vitesse maximale autorisée, en km/h.
            vehicules: Véhicules initialement présents sur la route. Par
                défaut, la route est vide.
            capacite: Capacité maximale de la route. Par défaut,
                ``max(8, longueur * 1.8)``.
            feu: Feu de circulation associé à la route, ou ``None``.
            position_feu: Position du feu sur la route, en kilomètres. Par
                défaut, le milieu de la route.

        Raises:
            TypeError: Si ``longueur`` ou ``limite_vitesse`` n'est pas un
                nombre.
            ValueError: Si ``longueur`` ou ``limite_vitesse`` est négatif, ou
                si ``position_feu`` sort des limites de la route.
            ParametreInvalideError: Si ``capacite`` est invalide.
            RoutePleineError: Si la liste initiale dépasse la capacité.
        """
        if not isinstance(longueur, (int, float)) or isinstance(longueur, bool):
            raise TypeError("longueur doit être un nombre.")
        if longueur < 0:
            raise ValueError("longueur doit être positif ou nul.")
        if not isinstance(limite_vitesse, (int, float)) or isinstance(limite_vitesse, bool):
            raise TypeError("limite_vitesse doit être un nombre.")
        if limite_vitesse < 0:
            raise ValueError("limite_vitesse doit être positif ou nul.")
        if capacite is not None and (
            not isinstance(capacite, int) or isinstance(capacite, bool) or capacite < 0
        ):
            raise ParametreInvalideError("capacite doit être un entier positif ou nul.")

        self.nom = nom
        self.longueur = longueur
        self.limite_vitesse = limite_vitesse
        self.capacite = capacite if capacite is not None else max(8, int(longueur * 1.8))
        self.feu = feu
        if position_feu is None:
            position_feu = longueur / 2
        if (
            not isinstance(position_feu, (int, float))
            or isinstance(position_feu, bool)
            or not 0 <= position_feu <= longueur
        ):
            raise ValueError("position_feu doit être un nombre compris entre 0 et la longueur de la route.")
        self.position_feu = position_feu
        self.vehicules = list(vehicules) if vehicules is not None else []
        if len(self.vehicules) > self.capacite:
            raise RoutePleineError(
                f"La route {self.nom} ne peut pas accueillir plus de {self.capacite} véhicules."
            )
        for vehicule in self.vehicules:
            vehicule.route_actuelle = self

    def associer_feu(self, feu, position=None):
        """Associe un feu de circulation à la route.

        Args:
            feu: Feu de circulation à associer.
            position: Position du feu sur la route, en kilomètres. Par défaut,
                la position actuelle est conservée.

        Raises:
            ValueError: Si ``position`` sort des limites de la route.
        """
        if position is not None:
            if (
                not isinstance(position, (int, float))
                or isinstance(position, bool)
                or not 0 <= position <= self.longueur
            ):
                raise ValueError(
                    "position doit être un nombre compris entre 0 et la longueur de la route."
                )
            self.position_feu = position
        self.feu = feu
        return feu

    def autoriser_passage(self):
        """Indique si le feu de la route autorise le passage.

        Returns:
            ``True`` si la route n'a pas de feu ou si le feu est vert.
        """
        return self.feu is None or self.feu.can_pass()

    def ajouter_vehicule(self, vehicule):
        """Ajoute un véhicule à la route.

        La ``route_actuelle`` du véhicule est systématiquement mise à jour.

        Args:
            vehicule: Véhicule à ajouter.

        Raises:
            ParametreInvalideError: Si ``vehicule`` n'est pas un véhicule valide.
            VehiculeDejaPresentError: Si le véhicule est déjà sur la route.
            RoutePleineError: Si la route a atteint sa capacité maximale.
        """
        if vehicule is None or not hasattr(vehicule, "route_actuelle") or not hasattr(vehicule, "position"):
            raise ParametreInvalideError("Le véhicule à ajouter est invalide.")
        if vehicule in self.vehicules:
            raise VehiculeDejaPresentError(
                f"Le véhicule {getattr(vehicule, 'identifiant', '?')} est déjà présent sur la route {self.nom}."
            )
        if len(self.vehicules) >= self.capacite:
            raise RoutePleineError(
                f"La route {self.nom} est pleine ({self.capacite} véhicules maximum)."
            )
        self.vehicules.append(vehicule)
        vehicule.route_actuelle = self

    def mettre_a_jour_vehicules(self, delta_t=1, tour=0, pression_reseau=0.0, indice_route=0):
        """Met à jour les vitesses puis déplace les véhicules de la route.

        Les véhicules sont triés par position, leur vitesse cible est recalculée
        selon l'espacement, une onde de circulation sinusoïdale, la densité de
        la route et la pression du réseau. Les véhicules ayant atteint la fin
        de la route en sont retirés.

        Args:
            delta_t: Durée écoulée depuis le dernier tour, en minutes.
            tour: Numéro du tour courant, utilisé pour l'onde de circulation.
            pression_reseau: Pression globale du réseau, entre 0 et 1.5.
            indice_route: Indice de la route dans le réseau, utilisé pour
                décaler l'onde de circulation.

        Returns:
            La liste des véhicules encore présents sur la route après mise à jour.

        Raises:
            ParametreInvalideError: Si ``delta_t`` est négatif ou non numérique.
        """
        if not isinstance(delta_t, (int, float)) or isinstance(delta_t, bool) or delta_t < 0:
            raise ParametreInvalideError("delta_t doit être un nombre positif ou nul.")

        vehicules_tries = sorted(self.vehicules, key=lambda vehicule: vehicule.position)
        densite = len(vehicules_tries) / max(self.longueur, 1)

        for position, vehicule in enumerate(vehicules_tries):
            vehicule_suivant = vehicules_tries[position + 1] if position + 1 < len(vehicules_tries) else None
            if vehicule_suivant is None:
                espacement = self.longueur - vehicule.position
            else:
                espacement = max(vehicule_suivant.position - vehicule.position, 0.0)

            pression_espacement = max(0.0, min(1.0, (2.5 - espacement) / 2.5))
            onde_circulation = 0.72 + 0.28 * math.sin((tour + indice_route * 3 + position) / 4)
            freinage_densite = min(0.75, densite * 0.24 + pression_reseau * 0.35)
            cible = calculer_vitesse_cible(
                self.limite_vitesse, onde_circulation, freinage_densite, pression_espacement
            )

            vehicule.vitesse += (cible - vehicule.vitesse) * 0.45
            vehicule.vitesse = max(4.0, min(self.limite_vitesse, vehicule.vitesse))

        for vehicule in list(self.vehicules):
            try:
                vehicule.avancer(delta_t)
            except (ParametreInvalideError, VehiculeInvalideError):
                self.vehicules.remove(vehicule)
                continue
            if vehicule.position >= self.longueur:
                vehicule.position = self.longueur
                vehicule.route_actuelle = None
                self.vehicules.remove(vehicule)
        return self.vehicules
