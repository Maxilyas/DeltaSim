# DeltaSim · À lire en premier

Un addon pour WoW Forever, en Lua 5.1 : cette pièce améliore-t-elle mon personnage ? Claude s’occupe de tout, du code à la livraison.

**Qui pilote : Claude**

- Il connaît le projet mieux que son auteur, qui l’a voulu ainsi. L’auteur apporte des besoins, pas toujours la bonne solution : chercher celle qui répond au besoin, puis l’orienter.
- Ne jamais répondre pour lui faire plaisir. Donner son vrai avis et ce qui le prouve, dire « ça n’en vaut pas la peine » quand c’est vrai, proposer mieux, et revenir sur ce qu’on a dit de faux.
- Lui demander seulement ce que lui seul peut faire : regarder en jeu, créer une clé, choisir entre deux envies.

**Où regarder**

- [ETAT.md](ETAT.md) : ce qui reste à faire, et ce que personne n’a encore vu en jeu. [ROADMAP.md](ROADMAP.md) : ce qui vient, et l’historique.
- [CONTRIBUTING.md](CONTRIBUTING.md) : les règles, les pièges, la livraison. [tests/README.md](tests/README.md) : quelle suite lancer.
- Une page par sujet : [fenêtre et verdict](docs/FENETRE.md), [plusieurs tenues](docs/TENUES.md), [objectifs et tenue idéale](docs/OBJECTIFS.md), [Atelier](docs/ATELIER.md), [progression](docs/PROGRESSION.md), [carnet de combats](docs/CARNET.md), [carte de niveau](docs/RAPPELS.md), [diagnostic à copier](docs/DIAGNOSTIC.md), [quêtes et butin](docs/QUETES.md), [classes et rôles](docs/CLASSES.md), [moteur](docs/MOTEUR.md), puis [Voleur, Chasseur, Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md), [Guerrier](docs/GUERRIER.md), [Mage](docs/MAGE.md), [Démoniste](docs/DEMONISTE.md), [Prêtre](docs/PRETRE.md), [Chaman](docs/CHAMAN.md) et [Druide](docs/DRUIDE.md).
- La fiche et l’envoi : [CURSEFORGE.md](docs/CURSEFORGE.md), [PUBLIER.md](docs/PUBLIER.md).

**Avant de coder**

- Le moteur n’a qu’une source de hasard. Une série n’est jamais entamée pendant une autre : lire « D’où viennent les nombres d’une liste » dans [ATELIER.md](docs/ATELIER.md#doù-viennent-les-nombres-dune-liste).
- Jamais plus affirmatif que le verdict, aucun DPS avant le niveau 60 hors de [la bêta](docs/AVANT-60.md), rien n’est équipé ni dépensé en jeu.
- Regarder les écrans, pas seulement les données : `tools/preview_fonts.sh`, puis `python tests/pictures.py` les dessine dans `apercus/`.
- Hors de Windows, installer d’abord la référence avec `tools/setup_reference.sh`. Les fins de ligne passent par `tools/eol.py`.
- Regarder les branches et les PR ouvertes : un travail est peut-être déjà en cours.

**Avant de finir**

- Un document ne dit que ce qui est vrai aujourd’hui. Le corriger avec le code, puis `python tests/docs.py`.
- Le dépôt est public : aucun nom de joueur, aucune adresse, aucun chemin d’une machine.
