# Développer et livrer DeltaSim

Le [dépôt DeltaSim](https://github.com/Maxilyas/DeltaSim) contient les sources de l’addon, les données générées, les références de simulation, les tests et la documentation. Une seule copie de travail par machine suffit. Le dossier `Interface/AddOns/DeltaSim` reçoit le résultat testé.

Pour travailler à plusieurs, consulter [les tâches de Claude et Codex](COLLABORATION.md) et le modèle de passation en fin de page.

## Reprendre un chantier

1. Lire [l’état des lieux](ETAT.md) et les dernières entrées du [journal](ROADMAP.md). Vérifier sur GitHub si une branche traite déjà le sujet.
2. Examiner `git status -sb`. En présence de changements locaux, les mettre à l’abri sur leur branche avant de changer de contexte.
3. Partir de la dernière version de `main`.

```sh
git switch main
git pull --ff-only origin main
git switch -c codex/sujet
```

Si le projet est absent de la machine, commencer une seule fois par `git clone https://github.com/Maxilyas/DeltaSim.git`, puis `cd DeltaSim`. Pour travailler à plusieurs, réserver une branche à chaque tâche et ouvrir une demande de fusion. Signaler le problème reproduit, le test ajouté et l’effet mesuré sur les profils concernés. Reprendre les derniers changements de `main` avant la validation finale.

## Préparer le ZIP depuis le dépôt

Depuis la racine, avec Python 3 récent (testé sous Windows avec Python 3.14), installer les dépendances dans un environnement virtuel. Puis lancer la validation.

```sh
python -m pip install lupa Pillow
python tools/refresh.py release
```

Cette commande fonctionne à partir des références déjà versionnées. Elle rejoue les simulations Lua, recalcule les comparaisons d’objets et les rapports, contrôle le contenu du ZIP et teste l’interface avec un client simulé. Les rendus graphiques utilisent les polices Segoe UI si elles sont disponibles.

- **DeltaSim.zip** est la copie à installer. Sa mise à jour intervient après les contrôles.
- **DeltaSim-x.y.z.zip** contient les mêmes octets. L’installateur utilise ce nom versionné pour identifier chaque version. Conserver la version précédente pour le retour arrière.
- Les ZIP, les dépendances locales, les aperçus et les fichiers du compte restent hors de Git. Le bouton GitHub *Download ZIP* fournit les sources du projet.
- Pour chaque modification du code livré après une installation, incrémenter la version dans le manifeste, la clé de cache dans `Auto.lua` et le guide. Une archive déjà installée sert de référence pour détecter les modifications locales.

Relire `git diff` et documenter les mesures et les limites dans `ETAT.md` et `ROADMAP.md`. Les fichiers de résultats font partie de la livraison. Après fusion, vérifier le commit de `main` utilisé pour la version et le noter avec l’empreinte SHA-256 du ZIP.

## Installation et mise à jour des références

Pour un premier essai, extraire le dossier `DeltaSim` du ZIP dans `Interface/AddOns` et relancer le client. Si `RogueSim` existe encore, le déplacer hors de `AddOns` avant de lancer le jeu. La sauvegarde `DeltaSimDB` démarre vide. Le [guide de test](tests/README.md) contient la liste des vérifications en jeu.

Sur la machine de livraison configurée avec `.ref/forever` à la révision du catalogue, le client et l’ancienne archive, utiliser les contrôles supplémentaires ci-dessous. La variable `DELTASIM_ADDONS` permet d’indiquer le dossier `Interface/AddOns`.

```sh
python tools/refresh.py release --local
python tools/install.py
python tools/install.py --apply --defer-in-game
```

La première commande ajoute le contrôle des catalogues et le test de retour arrière dans un répertoire temporaire. La deuxième simule la mise à jour. La troisième applique les fichiers si WoW est fermé. Pour attendre la fermeture de cette session sous Windows, utiliser `python tools/install.py --apply --wait-for-exit`. Cette commande s’arrête après une installation ou si une autre livraison a remplacé celle qui était en attente. Le dossier de sauvegardes du personnage reste intact.

Pour intégrer une nouvelle révision de WoWSims, suivre [la procédure de mise à jour](tests/README.md). C’est ce chantier qui nécessite les sources WoWSims, Go et les générateurs. Vérifier les changements de données et de mécaniques avant de renouveler les valeurs de référence.

## Identité et distribution

La [fiche CurseForge](docs/CURSEFORGE.md) contient les textes, les images et les changelogs. Après une fusion sur `main`, [un travail GitHub](.github/workflows/release.yml) refait l’archive avec `tools/archive.py`, la contrôle et la publie ([PUBLIER.md](docs/PUBLIER.md)). Le dossier distribué contient le manifeste, les modules Lua, les textures et la licence. Le [guide](docs/GUIDE.md) et les rapports restent dans le dépôt.

Le programme d’installation local accepte un dossier absent ou une installation reconnue octet par octet. Il prépare le nouveau dossier hors de `AddOns`, conserve le précédent sous `Interface/DeltaSim-backup-…` et le rétablit si l’activation échoue. Il refuse les modifications locales et les doubles installations. Les anciennes archives versionnées servent de référence pour ce contrôle.

`python tools/branding.py` redessine le logo. `python tools/showcase.py animation gallery` redessine l’animation et les images de la fiche CurseForge, avec les fenêtres et les nombres de l’addon. Les polices viennent de `tools/preview_fonts.sh`.
