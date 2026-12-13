"""Implémentation Numba des noyaux numériques.

Ce module n'est importé que si Numba est installé. Les fonctions compilées
``@njit`` conservent la même signature que :mod:`performance.kernels`.
"""

from numba import njit


@njit(cache=True)
def calculer_vitesse_cible(limite_vitesse, onde_circulation, freinage_densite, pression_espacement):
    """Version Numba de :func:`performance.kernels.calculer_vitesse_cible`."""
    cible = limite_vitesse * onde_circulation * (1 - freinage_densite) * (1 - 0.8 * pression_espacement)
    if cible < 6.0:
        return 6.0
    if cible > limite_vitesse:
        return limite_vitesse
    return cible


@njit(cache=True)
def calculer_nouvelle_position(position, vitesse, delta_t, longueur):
    """Version Numba de :func:`performance.kernels.calculer_nouvelle_position`."""
    distance = max(vitesse, 0.0) * (delta_t / 60.0)
    nouvelle_position = position + distance
    if nouvelle_position >= longueur:
        return longueur, max(longueur - position, 0.0), True
    return nouvelle_position, distance, False
