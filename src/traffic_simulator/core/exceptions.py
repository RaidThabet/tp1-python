"""Exceptions personnalisées du simulateur de trafic.

Les exceptions métier héritent des exceptions natives correspondantes
(``ValueError``, ``FileNotFoundError``, ``ZeroDivisionError``) afin de rester
compatibles avec le code appelant qui capture déjà ces types.
"""


class SimulateurError(Exception):
    """Exception de base du package simulateur."""


class ParametreInvalideError(SimulateurError, ValueError):
    """Paramètre invalide fourni à une fonction du simulateur."""


class VehiculeInvalideError(ParametreInvalideError):
    """État invalide d'un véhicule (position ou vitesse)."""


class RoutePleineError(ParametreInvalideError):
    """La route a atteint sa capacité maximale."""


class VehiculeDejaPresentError(ParametreInvalideError):
    """Le véhicule est déjà présent sur la route."""


class FichierConfigurationIntrouvableError(SimulateurError, FileNotFoundError):
    """Le fichier de configuration demandé n'existe pas."""


class ConfigurationInvalideError(SimulateurError, ValueError):
    """Le fichier de configuration est illisible ou mal formé."""


class DonneesManquantesError(SimulateurError, ValueError):
    """Des données nécessaires à un calcul sont absentes ou invalides."""


class CalculStatistiqueError(SimulateurError, ZeroDivisionError):
    """Un calcul statistique a échoué, par exemple une division par zéro."""
