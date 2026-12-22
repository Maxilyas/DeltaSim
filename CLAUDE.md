# DeltaSim · Relais pour Claude

**La 0.24.0 remplace toutes les anciennes fenêtres par une seule, à cinq pages** : [fenêtre](docs/FENETRE.md), [objectifs et tenue idéale](docs/OBJECTIFS.md), [Atelier](docs/ATELIER.md), [progression](docs/PROGRESSION.md), [moteur](docs/MOTEUR.md). Claude a repris l’ensemble du projet, rendu et livraison compris. Reprendre à partir des tâches ouvertes de [ETAT.md](ETAT.md).

Avant de coder :

- Le moteur n’a qu’une source de hasard. Une série n’est jamais entamée pendant une autre : lire « D’où viennent les nombres d’une liste » dans [ATELIER.md](docs/ATELIER.md).
- Jamais plus affirmatif que le verdict, aucun DPS avant le niveau 60, rien n’est équipé ni dépensé en jeu.
- Regarder les écrans, pas seulement les données : `tools/preview_fonts.sh`, puis `python tests/pictures.py` les dessine dans `apercus/`.
- Hors de Windows, installer d’abord la référence avec `tools/setup_reference.sh`. Les fins de ligne passent par `tools/eol.py`.

Lire [le tableau et les fiches](COLLABORATION.md) pour le partage du travail. Vérifier les branches et PR existantes pour reprendre les travaux en cours.
