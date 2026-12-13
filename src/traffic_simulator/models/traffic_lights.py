"""Gestion des feux de circulation aux intersections du réseau routier.

Un feu suit le cycle ``RED -> GREEN -> ORANGE -> RED``. Chaque état possède une
durée propre, exprimée dans l'unité de temps utilisée par la simulation.
"""

RED = "RED"
GREEN = "GREEN"
ORANGE = "ORANGE"

ETATS_VALIDES = (RED, GREEN, ORANGE)


def _valider_duree(nom, duree):
    """Vérifie qu'une durée est un nombre strictement positif.

    Args:
        nom: Nom du paramètre, utilisé dans le message d'erreur.
        duree: Valeur à valider.

    Raises:
        TypeError: Si ``duree`` n'est pas un nombre.
        ValueError: Si ``duree`` est négative ou nulle.
    """
    if not isinstance(duree, (int, float)) or isinstance(duree, bool):
        raise TypeError(f"{nom} doit être un nombre.")
    if duree <= 0:
        raise ValueError(f"{nom} doit être strictement positif.")


class TrafficLight:
    """Feu de circulation contrôlant le passage des véhicules.

    Attributes:
        light_id: Identifiant du feu (par exemple ``"F1"``).
        state: État courant du feu (``RED``, ``GREEN`` ou ``ORANGE``).
        red_duration: Durée de l'état rouge.
        green_duration: Durée de l'état vert.
        orange_duration: Durée de l'état orange.
        timer: Temps écoulé dans l'état courant.
    """

    CYCLE = (RED, GREEN, ORANGE)

    def __init__(
        self,
        light_id,
        red_duration=30,
        green_duration=25,
        orange_duration=5,
        state=RED,
    ):
        """Initialise un feu de circulation.

        Args:
            light_id: Identifiant du feu.
            red_duration: Durée de l'état rouge, strictement positive.
            green_duration: Durée de l'état vert, strictement positive.
            orange_duration: Durée de l'état orange, strictement positive.
            state: État initial du feu, ``RED`` par défaut.

        Raises:
            TypeError: Si une durée n'est pas un nombre ou si ``light_id``
                n'est pas une chaîne de caractères.
            ValueError: Si une durée est négative ou nulle, ou si ``state``
                n'appartient pas à ``{RED, GREEN, ORANGE}``.
        """
        if not isinstance(light_id, str) or not light_id.strip():
            raise ValueError("light_id doit être une chaîne de caractères non vide.")
        if state not in ETATS_VALIDES:
            raise ValueError(
                f"state doit appartenir à {ETATS_VALIDES}, reçu : {state!r}."
            )

        _valider_duree("red_duration", red_duration)
        _valider_duree("green_duration", green_duration)
        _valider_duree("orange_duration", orange_duration)

        self.light_id = light_id
        self.red_duration = red_duration
        self.green_duration = green_duration
        self.orange_duration = orange_duration
        self.state = state
        self.timer = 0

    @property
    def duration_courante(self):
        """Durée de l'état courant."""
        return {
            RED: self.red_duration,
            GREEN: self.green_duration,
            ORANGE: self.orange_duration,
        }[self.state]

    def _etat_suivant(self):
        """Retourne l'état suivant dans le cycle, sans modifier le feu."""
        index = self.CYCLE.index(self.state)
        return self.CYCLE[(index + 1) % len(self.CYCLE)]

    def change_state(self):
        """Passe le feu à l'état suivant et réinitialise le compteur.

        Le cycle est ``RED -> GREEN -> ORANGE -> RED``.

        Returns:
            Le nouvel état du feu.
        """
        self.state = self._etat_suivant()
        self.timer = 0
        return self.state

    def update(self, elapsed_time):
        """Fait avancer le temps du feu et change d'état si nécessaire.

        Lorsque le temps écoulé dans l'état courant atteint sa durée, le feu
        passe automatiquement à l'état suivant. Un temps écoulé supérieur à
        plusieurs durées peut donc provoquer plusieurs changements d'état.

        Args:
            elapsed_time: Temps écoulé, positif ou nul.

        Returns:
            L'état du feu après mise à jour.

        Raises:
            TypeError: Si ``elapsed_time`` n'est pas un nombre.
            ValueError: Si ``elapsed_time`` est négatif.
        """
        if not isinstance(elapsed_time, (int, float)) or isinstance(elapsed_time, bool):
            raise TypeError("elapsed_time doit être un nombre.")
        if elapsed_time < 0:
            raise ValueError("elapsed_time doit être positif ou nul.")

        self.timer += elapsed_time
        while self.timer >= self.duration_courante:
            self.timer -= self.duration_courante
            self.state = self._etat_suivant()
        return self.state

    def can_pass(self):
        """Indique si le feu autorise le passage.

        Returns:
            ``True`` uniquement lorsque le feu est vert.
        """
        return self.state == GREEN

    def reset(self):
        """Réinitialise le feu à l'état rouge et remet le compteur à zéro."""
        self.state = RED
        self.timer = 0

    def get_state(self):
        """Retourne l'état courant du feu."""
        return self.state

    def __repr__(self):
        """Représentation lisible du feu."""
        return (
            f"TrafficLight(light_id={self.light_id!r}, state={self.state!r}, "
            f"timer={self.timer})"
        )
