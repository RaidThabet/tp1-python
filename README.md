# Simulateur de trafic routier

[![CI](https://github.com/RaidThabet/tp1-python/actions/workflows/ci.yml/badge.svg)](https://github.com/RaidThabet/tp1-python/actions/workflows/ci.yml)

Package Python de simulation de déplacement de véhicules sur un réseau
routier. Il modélise des routes, des véhicules et un réseau, puis fait évoluer
la circulation tour par tour en collectant des statistiques (vitesses,
congestion, pression du réseau).

## Fonctionnalités

- Modélisation des véhicules (position, vitesse, route courante) avec
  déplacement, sortie de route et changement de route.
- Modélisation des routes avec régulation de vitesse selon l'espacement, la
  densité et la pression du réseau.
- Feux de circulation (`TrafficLight`) associés à une route : cycle
  `RED → GREEN → ORANGE → RED`, arrêt des véhicules au feu rouge ou orange.
- Gestion d'un réseau routier composé de routes et d'intersections.
- Moteur de simulation configurable (nombre de tours, durée d'un tour,
  chargement d'une configuration JSON, injection automatique de véhicules).
- Analyse statistique : vitesse moyenne, zones de congestion, temps de parcours.
- Export des résultats au format JSON et génération d'un graphique Matplotlib.
- Documentation HTML générée avec Sphinx à partir des docstrings.
- Suite de tests unitaires `pytest` couvrant les cas nominaux, limites et
  invalides.
- Intégration continue GitHub Actions sur `main` et les branches `feature/*`.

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

Ou depuis une distribution construite :

```bash
pip install dist/traffic_simulator_raidthabet-1.1.0-py3-none-any.whl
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
`statistiques.png` et peut exporter les résultats en JSON.

Exemple d'utilisation directe dans du code Python :

```python
from traffic_simulator import (
    Simulateur,
    afficher_statistiques,
    exporter_statistiques,
)

# Réseau de démonstration par défaut
simulateur = Simulateur()

# Ou charger la configuration fournie avec le package :
# simulateur = Simulateur("data/config_reseau.json")

statistiques = simulateur.lancer_simulation(n_tours=30, delta_t=1)

afficher_statistiques(statistiques, "statistiques.png")
exporter_statistiques(statistiques, "resultats.json")

dernier_tour = statistiques[-1]
print(dernier_tour["vitesse_moyenne"])
```

## Feux de circulation

Un feu de circulation suit le cycle `RED → GREEN → ORANGE → RED`. Il est
associé à une route via les paramètres `feu` et `position_feu` :

```python
from traffic_simulator import Route, TrafficLight, Vehicule

feu = TrafficLight("F1", red_duration=20, green_duration=25, orange_duration=5)
route = Route("A1", 12, 80, feu=feu, position_feu=8)
vehicule = Vehicule(7.0, 50, route, "V1")
route.ajouter_vehicule(vehicule)

vehicule.avancer(delta_t=1)   # le véhicule s'arrête à 8 km si le feu est rouge
feu.update(20)               # le feu passe au vert
vehicule.avancer(delta_t=1)  # le véhicule peut reprendre son déplacement
```

Chaque tour de simulation met automatiquement à jour les feux du réseau.

Format d'une configuration JSON :

```json
{
  "routes": [
    {
      "nom": "A1",
      "longueur": 12,
      "limite_vitesse": 80,
      "feu": {
        "light_id": "F-A1",
        "position": 8,
        "red_duration": 20,
        "green_duration": 25,
        "orange_duration": 5
      },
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

## Installation depuis TestPyPI

Le nom `traffic-simulator` étant refusé par TestPyPI (trop proche d'un projet
existant), la distribution publiée porte le nom
`traffic-simulator-raidthabet` :

```bash
python -m venv client_env
source client_env/bin/activate
pip install \
  --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple \
  traffic-simulator-raidthabet==1.0.0
```

Page du package :
https://test.pypi.org/project/traffic-simulator-raidthabet/1.0.0/

## Client de démonstration

`client.py` est indépendant du projet source. Il charge la configuration
embarquée, ajoute une route et trois véhicules, lance 30 tours, affiche le
bilan et exporte les résultats :

```bash
python client.py
```

La sortie attendue est conservée dans `client_execution.txt` et les résultats
sont écrits dans `resultats_client.json`.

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

## Intégration continue

Le workflow `.github/workflows/ci.yml` s'exécute à chaque push sur `main` et
sur les branches `feature/*`, ainsi qu'à chaque Pull Request vers `main`. Il
installe le package en mode développement et lance toute la suite `pytest`
avec la couverture, sur Python 3.10 et 3.12.

```bash
# Reproduire la CI en local
python -m pip install -e ".[test]"
python -m pytest -v --cov --cov-report=term-missing
```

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

Le moteur actif est exposé par
`traffic_simulator.performance.moteur_actif()`.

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
├── src/traffic_simulator/ # package distribuable
│   ├── core/              # moteur de simulation et analyseur
│   ├── models/            # véhicules, routes, réseau
│   ├── out/               # affichage et export des résultats
│   ├── performance/       # noyaux Python, Numba, Cython
│   └── data/              # configuration du réseau
├── tests/                 # tests unitaires pytest
├── docs/                  # sources et sortie Sphinx
├── dist/                  # sdist et wheel construits
├── client.py              # client indépendant du projet source
├── main.py                # point d'entrée de démonstration
├── pyproject.toml
├── LICENSE
└── README.md
```

## Auteur

Raid Thabet — ING 3 INFO.
