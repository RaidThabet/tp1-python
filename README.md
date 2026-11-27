# Simulateur de trafic routier

Package Python de simulation de déplacement de véhicules sur un réseau
routier. Il modélise des routes, des véhicules et un réseau, puis fait évoluer
la circulation tour par tour en collectant des statistiques (vitesses,
congestion, pression du réseau).

## Fonctionnalités

- Modélisation des véhicules (position, vitesse, route courante) avec
  déplacement, sortie de route et changement de route.
- Modélisation des routes avec régulation de vitesse selon l'espacement, la
  densité et la pression du réseau.
- Gestion d'un réseau routier composé de routes et d'intersections.
- Moteur de simulation configurable (nombre de tours, durée d'un tour,
  chargement d'une configuration JSON, injection automatique de véhicules).
- Analyse statistique : vitesse moyenne, zones de congestion, temps de parcours.
- Export des résultats au format JSON et génération d'un graphique Matplotlib.
- Documentation HTML générée avec Sphinx à partir des docstrings.
- Suite de tests unitaires `pytest` couvrant les cas nominaux, limites et
  invalides.

## Prérequis

- Python 3.10 ou supérieur
- `pip`
- Les dépendances Python listées ci-dessous

## Installation

Depuis la racine du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Pour installer également les outils de test et de documentation :

```bash
pip install -e ".[test,docs]"
```

## Utilisation

Lancer la simulation de démonstration (120 tours, réseau par défaut) :

```bash
python main.py
```

Le script affiche un résumé dans la console, enregistre le graphique dans
`out/statistiques.png` et peut exporter les résultats en JSON.

Exemple d'utilisation directe dans du code Python :

```python
from core.simulateur import Simulateur
from out.affichage import afficher_statistiques
from out.export import exporter_statistiques

# Réseau de démonstration par défaut
simulateur = Simulateur()

# Ou charger une configuration JSON :
# simulateur = Simulateur("data/config_reseau.json")

statistiques = simulateur.lancer_simulation(n_tours=30, delta_t=1)

afficher_statistiques(statistiques)
exporter_statistiques(statistiques, "out/resultats.json")

dernier_tour = statistiques[-1]
print(dernier_tour["vitesse_moyenne"])
```

Format d'une configuration JSON :

```json
{
  "routes": [
    {
      "nom": "A1",
      "longueur": 12,
      "limite_vitesse": 80,
      "vehicules": [
        {"identifiant": "V1", "position": 0, "vitesse": 30}
      ]
    }
  ],
  "intersections": [
    {"nom": "I1", "coordonnees": [0, 0]}
  ]
}
```

## Tests

Depuis la racine du projet :

```bash
# Tous les tests
python -m pytest -v

# Un module particulier
python -m pytest tests/test_vehicule.py -v

# Filtrer par mot-clé
python -m pytest -k congestion -v
```

La configuration pytest se trouve dans `pyproject.toml`.

## Optimisation et profilage

Le package sélectionne automatiquement le moteur de calcul le plus rapide
disponible : Cython compilé, puis Numba, puis Python pur.

```bash
# Profilage cProfile
python scripts/profile_simulation.py

# Comparaison Python / Cython / Numba
python scripts/benchmark_optimisations.py

# Accélération Cython
pip install ".[perf]"
python setup_cython.py build_ext --inplace

# Accélération Numba (utilisée automatiquement si installée)
pip install numba
```

Le moteur actif est exposé par `performance.moteur_actif()`.

## Couverture des tests

```bash
pip install ".[test]"
python -m pytest --cov --cov-report=term-missing
```

## Documentation

Générer la documentation HTML :

```bash
pip install -r requirements-docs.txt
sphinx-build -b html docs docs/_build/html
```

Ouvrir ensuite `docs/_build/html/index.html`.

## Organisation du projet

```
tp1/
├── core/                  # moteur de simulation et analyseur
│   ├── analyseur.py
│   └── simulateur.py
├── models/                # véhicules, routes, réseau
│   ├── reseau.py
│   ├── route.py
│   └── vehicule.py
├── out/                   # affichage et export des résultats
│   ├── affichage.py
│   └── export.py
├── tests/                 # tests unitaires pytest
├── docs/                  # sources et sortie Sphinx
├── data/                  # configuration du réseau
├── main.py                # point d'entrée de démonstration
├── pyproject.toml
└── README.md
```

## Auteur

Raid Thabet — ING 3 INFO.
