# cython: language_level=3
"""Implémentation Cython des noyaux numériques.

Compiler avec ``python setup_cython.py build_ext --inplace``.
Les fonctions exposées ont la même signature que :mod:`performance.kernels`.
"""


def calculer_vitesse_cible(double limite_vitesse, double onde_circulation,
                           double freinage_densite, double pression_espacement):
    cdef double cible = (limite_vitesse * onde_circulation
                         * (1 - freinage_densite)
                         * (1 - 0.8 * pression_espacement))
    if cible < 6.0:
        return 6.0
    if cible > limite_vitesse:
        return limite_vitesse
    return cible


def calculer_nouvelle_position(double position, double vitesse,
                               double delta_t, double longueur):
    cdef double vitesse_positive = vitesse if vitesse > 0.0 else 0.0
    cdef double distance = vitesse_positive * (delta_t / 60.0)
    cdef double nouvelle_position = position + distance
    if nouvelle_position >= longueur:
        return longueur, max(longueur - position, 0.0), True
    return nouvelle_position, distance, False
