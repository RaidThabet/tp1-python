# Rapport de tests — Simulateur de trafic routier

## Environnement

- Python 3.14.7
- pytest 9.1.1
- Commande : `python -m pytest -v`
- Date : 27/11/2026

## Résultats

| Indicateur | Valeur |
|---|---|
| Tests exécutés | 45 |
| Tests réussis | 45 |
| Tests échoués | 0 |
| Durée | 0,40 s |

### Répartition par fichier

| Fichier | Tests | Partie testée |
|---|---:|---|
| `tests/test_vehicule.py` | 6 | Initialisation, déplacement, vitesse négative, sortie de route, changement de route |
| `tests/test_route.py` | 11 | Initialisation valide/invalide, ajout, vitesse bornée, déplacement, retrait, densité, route vide |
| `tests/test_reseau.py` | 4 | Ajout de routes, recherche par nom, intersections, affichage |
| `tests/test_analyseur.py` | 7 | Vitesse moyenne, zones de congestion, temps de parcours |
| `tests/test_simulateur.py` | 13 | Configuration, injection, statistiques, paramètres invalides, déplacement et contraintes réseau |
| `tests/test_export.py` | 2 | Écriture JSON et création du dossier parent |
| `tests/test_affichage.py` | 2 | Cas sans statistiques, génération du graphique et résumé |

## Anomalies détectées et corrections

| # | Anomalie | Correction |
|---|---|---|
| 1 | `Simulateur.lancer_simulation` acceptait un nombre de tours négatif et renvoyait silencieusement une liste vide. | Ajout d'une validation : `ValueError` si `n_tours < 0`, `TypeError` si `n_tours` n'est pas un entier. |
| 2 | `delta_t` nul ou négatif n'était pas rejeté, ce qui pouvait produire des positions incohérentes. | Ajout d'une validation : `ValueError` si `delta_t <= 0`, `TypeError` si `delta_t` n'est pas un nombre. |
| 3 | `Route` acceptait une longueur ou une limite de vitesse négative ou d'un type incorrect. | Ajout d'une validation dans le constructeur (`ValueError` / `TypeError`). |
| 4 | Aucun test de bout en bout ne vérifiait le déplacement des véhicules et le respect des contraintes du réseau pendant une simulation. | Ajout de `test_simulation_deplace_les_vehicules_et_respecte_le_reseau`. |
| 5 | Le chemin complet d'affichage (graphique + résumé) n'était pas testé. | Ajout de `test_affichage_genere_le_graphique_et_le_resume`. |
| 6 | `README.md` absent. | Ajout du README complet (présentation, fonctionnalités, prérequis, installation, utilisation, tests, documentation). |
| 7 | `pyproject.toml` absent ; la configuration pytest était isolée dans `pytest.ini`. | Ajout de `pyproject.toml` (métadonnées, dépendances, configuration pytest) et migration de la configuration. |

## Classes de cas couvertes

- **Cas nominal** : chargement de configuration, simulation complète, calculs statistiques.
- **Cas limite** : route vide, véhicule sans route, véhicule dépassant la fin de route, route dense, zéro tour, vitesse négative.
- **Cas invalide** : nombre de tours négatif ou de mauvais type, `delta_t` nul/négatif/non numérique, dimensions de route négatives ou non numériques, fichier de configuration introuvable.
- **Cohérence** : vitesse bornée par la limite de la route, véhicules retirés à la fin de la route, positions dans les bornes du réseau, statistiques cohérentes entre elles.
