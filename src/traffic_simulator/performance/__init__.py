"""Sélection du moteur de calcul le plus rapide disponible.

Ordre de préférence : Cython compilé, puis Numba, puis Python pur. Le repli
Python garantit que le package reste utilisable sans dépendance optionnelle.
"""

from .kernels import calculer_nouvelle_position, calculer_vitesse_cible

MOTEUR = "python"

try:  # pragma: no cover - dépend du module compilé
    from .kernels_cython import calculer_nouvelle_position, calculer_vitesse_cible

    MOTEUR = "cython"
except ImportError:  # pragma: no cover - chemin de repli
    try:
        import numba  # noqa: F401
    except ImportError:
        pass
    else:  # pragma: no cover - dépend de Numba
        from .kernels_numba import calculer_nouvelle_position, calculer_vitesse_cible

        MOTEUR = "numba"


def moteur_actif():
    """Retourne le nom du moteur de calcul utilisé (``python``, ``numba`` ou ``cython``)."""
    return MOTEUR
