"""Fonctions numériques accélérables par Cython ou Numba.

Le module fournit une implémentation Python pure de référence. Les modules
``kernels_cython`` (compilé) et ``kernels_numba`` (JIT) exposent les mêmes
fonctions avec des signatures identiques.
"""


def calculer_vitesse_cible(limite_vitesse, onde_circulation, freinage_densite, pression_espacement):
    """Calcule la vitesse cible d'un véhicule.

    Args:
        limite_vitesse: Vitesse maximale de la route, en km/h.
        onde_circulation: Facteur d'onde de circulation, entre 0 et 1.
        freinage_densite: Facteur de freinage lié à la densité, entre 0 et 1.
        pression_espacement: Pression liée à l'espacement, entre 0 et 1.

    Returns:
        La vitesse cible bornée entre 6 km/h et la limite de la route.
    """
    cible = limite_vitesse * onde_circulation * (1 - freinage_densite) * (1 - 0.8 * pression_espacement)
    return max(6.0, min(limite_vitesse, cible))


def calculer_nouvelle_position(position, vitesse, delta_t, longueur):
    """Calcule la nouvelle position d'un véhicule sur une route.

    Args:
        position: Position courante, en kilomètres.
        vitesse: Vitesse courante, en km/h.
        delta_t: Durée écoulée, en minutes.
        longueur: Longueur de la route, en kilomètres.

    Returns:
        Un triplet ``(position, distance, sortie)`` où ``position`` est la
        nouvelle position, ``distance`` la distance réellement parcourue et
        ``sortie`` vaut ``True`` si le véhicule a atteint la fin de la route.
    """
    distance = max(vitesse, 0.0) * (delta_t / 60.0)
    nouvelle_position = position + distance
    if nouvelle_position >= longueur:
        return longueur, max(longueur - position, 0.0), True
    return nouvelle_position, distance, False
