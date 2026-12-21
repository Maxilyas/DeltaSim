# DeltaSim · Relais pour Claude

**La 0.19.0 livre le mode Essentiel et la progression du niveau 1 au niveau 60** ([F4](docs/F4.md), [F5](docs/F5.md), [F6](docs/F6.md), [vues](docs/ESSENTIEL.md)). Claude a repris l’ensemble du projet, rendu et livraison compris. Reprendre à partir des tâches ouvertes de [ETAT.md](ETAT.md).

Regarder les écrans, pas seulement les données : `tools/preview_fonts.sh` puis `python tests/progression.py` dessinent les trois pages dans `apercus/`. Hors de Windows, installer d’abord la référence avec `tools/setup_reference.sh` pour `tools/levels.py`, `tests/modules.py` et `tests/data_check.py`.

Pour le travail partagé avec Codex, lire [le tableau et les fiches](COLLABORATION.md) et [l’état du projet](ETAT.md). F1, F2 et F3 sont fusionnées. Les fiches décrivent les mesures de départ et les tests de régression. Vérifier les branches et PR existantes pour reprendre les travaux en cours.

Le point de départ de F1 se reproduit depuis la racine avec `python tests/multi_check.py --profile sv_melee --samples 1000 --details`. Partager la preuve, les résultats et le commit selon le modèle de passation. Codex coordonne les changements communs et la livraison.
