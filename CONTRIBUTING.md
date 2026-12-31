# Contribuer à DeltaSim

Un avis de joueur vaut autant qu’une ligne de code. Tout passe par les [demandes GitHub](https://github.com/Maxilyas/DeltaSim/issues).

## Signaler un défaut

Écris ce que tu as fait, ce que tu attendais et ce que tu as vu, avec :

- [le diagnostic](docs/DIAGNOSTIC.md) : **Réglages**, puis **Un souci ?**, ou `/dsim diagnostic`. **Sélectionner**, puis Ctrl+C : le texte dit la version, ta classe, ton niveau, ce que le jeu répond, les erreurs gardées et tes derniers combats. Aucun nom n’y est écrit ;
- le message d’erreur, si le jeu en montre un : tape `/console scriptErrors 1`, puis recommence ;
- une capture, sans le nom d’un autre joueur.

**Un conseil te paraît mauvais pour ta classe ?** Dis quelle pièce, à quel niveau, et pourquoi. C’est ce qui aide le plus. Les choix d’un joueur de la classe peuvent devenir un contrôle (`tests/experts.py`).

## Ce que contient le dépôt

| Dossier | Contenu |
| --- | --- |
| `DeltaSim/` | L’addon, tel que le jeu le charge |
| `docs/` | Le guide, et une page par sujet pour qui veut modifier l’addon |
| `tests/` | Les contrôles, le client simulé et les combats enregistrés de WoWSims ([lequel fait quoi](tests/README.md)) |
| `tools/` | Ce qui écrit les données de l’addon, l’archive et les rapports |

[ETAT.md](ETAT.md) dit ce qui reste à faire, [ROADMAP.md](ROADMAP.md) ce qui vient.

## Préparer sa machine

Il faut Python 3 récent et Git. Lua 5.1 vient avec `lupa`.

```sh
git clone https://github.com/Maxilyas/DeltaSim.git
cd DeltaSim
python -m pip install lupa Pillow numpy
python tools/suites.py dock rolls     # deux contrôles, pour voir que tout marche
```

- **La base de WoWSims** sert à une suite et aux générateurs. Elle se pose dans `.ref/forever`, à la révision de `DeltaSim/Catalog.lua` ([commandes](tests/README.md#la-référence)).
- **Les polices des aperçus** : `bash tools/preview_fonts.sh`. Sans elles, les textes ne sont pas mesurés dans leurs boîtes.

## Modifier l’addon

1. Pars de `main`, une branche par sujet. Regarde d’abord les demandes et les branches ouvertes.
2. Reproduis le problème, puis écris le contrôle qui échoue.
3. Corrige. Une règle de combat cite en commentaire le fichier de WoWSims qui la justifie.
4. Rejoue les suites concernées, `python tests/docs.py` si tu as touché à un document, puis tout : `python tools/suites.py`.
5. Regarde les écrans, pas seulement les données : `python tests/pictures.py` les dessine dans `apercus/`.
6. Ouvre une demande de fusion. Dis ce que tu as mesuré, avant et après, et ce que tu n’as pas pu vérifier.

### Les règles

- **Jamais plus affirmatif que le verdict.** Un écart dans sa marge n’est ni un oui ni un non. Avant le niveau 60, un DPS calculé n’existe que dans [la bêta](docs/AVANT-60.md), allumée d’office, et il dit qu’il en vient.
- **Rien n’est fait à la place du joueur** : ni équiper, ni acheter, ni vendre, ni lancer un jet, ni envoyer un message. `tests/scenarios.py` refuse ces fonctions.
- **Aucun coefficient ajusté** pour faire passer un test. Une correction qui dégrade une moyenne parce qu’elle retire une compensation se garde, et s’écrit.
- **Le moteur n’a qu’une source de hasard.** Une série n’est jamais entamée pendant une autre ([pourquoi](docs/ATELIER.md#doù-viennent-les-nombres-dune-liste)).
- **Tout texte a sa clé** dans `Texts.lua` et dans `TextsEN.lua` ([comment](docs/FENETRE.md#deux-langues)).
- **Un fichier généré** ne se modifie pas à la main : sa première ligne nomme l’outil qui l’écrit. `Data.lua` et `Items.lua` font exception, leur outil n’est plus là.
- **Les fins de ligne** sont en CRLF presque partout, et Git ne les convertit pas. Passe par `tools/eol.py`, ou un éditeur qui les garde. Un `git diff --stat` qui annonce un fichier entier signale l’erreur.
- **Lua 5.1 fait foi**, comme dans le jeu.
- **Un nouvel appel au client** se vérifie avec `tests/client_api.py`.

### Pièges connus

- **Une moyenne qui recule n’est pas toujours une régression.** Deux erreurs se compensaient peut-être. Regarde les techniques une à une avant de juger un total.
- **À court de mana**, une rotation bascule pour quelques points. Mesure cette sensibilité avant de conclure ([exemple](docs/VOLEUR-CHASSEUR-PALADIN.md#règles-à-ne-pas-reperdre)).
- **Un fichier `*_results.json` plus ancien que le moteur** fausse le rapport : refais-le avec `--save`.
- **Un sort qui ne fait pas de dégâts lui-même**, comme un piège, n’a pas de nombre de lancers dans les références. Compte-les avec `TRACE_SEEDS`.
- **`next(talents)==nil` ne dit pas « illisible ».** Avant le niveau 60, `live.bare` est un arbre sans point, `live.unreadable` et `live.fallback` des talents que personne n’a lus. Les confondre a donné 51 talents à un joueur du niveau 10.
- **Une fiche gardée suit le joueur** tant qu’elle est restée égale à ce qui avait été lu (`state.imported`). N’y écris jamais une lecture vide : la suivante ressemblerait à un choix du joueur.
- **Une pièce du catalogue trouve une partie de ses champs chez d’autres.** `Armory.lua` range à part ce que plusieurs pièces ont en commun, et `i.phase` se lit comme avant. `pairs(i)` ne voit que ce que la pièce a en propre : un champ se demande par son nom, et `i.stats` ne se modifie jamais.
- **Ne change ni de branche ni de fichier pendant qu’une mesure tourne** : elle chargerait un autre état. Essaie ton idée dans une copie du dossier.

## Livrer une version

1. Le numéro change ensemble dans `DeltaSim/DeltaSim.toc`, `A.build` (`DeltaSim/Auto.lua`), le [README](README.md), les deux guides et [ETAT.md](ETAT.md). L’addon oublie alors les comparaisons gardées en mémoire.
2. Une entrée dans [l’historique](ROADMAP.md#historique), en français, et un changelog dans [CURSEFORGE.md](docs/CURSEFORGE.md), en anglais.
3. `python tools/refresh.py release` rejoue les combats enregistrés, refait [VALIDATION.md](VALIDATION.md), [EFFETS.csv](EFFETS.csv) et le tableau d’[ETAT.md](ETAT.md), construit l’archive et joue toutes les suites dessus. Il lui faut `.ref/forever`. S’il demande `tools/proof.py`, c’est que l’écart montré par le « ? » a changé : lance-le, puis recommence. `python tools/package.py --report` ne refait que les rapports.
4. Avant la fusion, GitHub joue tout sur quatre machines, en un quart d’heure : **Actions**, **Publier DeltaSim**, **Run workflow**, la branche, **Répétition** cochée. Rien n’est publié. En une commande : `gh api -X POST repos/Maxilyas/DeltaSim/actions/workflows/release.yml/dispatches -f ref=LA_BRANCHE -f "inputs[repetition]=true"`.
5. Après la fusion sur `main`, [GitHub](.github/workflows/release.yml) refait l’archive, la contrôle et la publie ([marche à suivre](docs/PUBLIER.md)).

Une version publiée ne change plus. Une correction prend un nouveau numéro.

**Essayer l’archive dans son propre jeu.** `python tools/refresh.py release --local`, puis `python tools/install.py` montre ce qui changerait, et `python tools/install.py --apply` l’installe, jeu fermé (`--wait-for-exit` attend sa fermeture, sous Windows). `DELTASIM_ADDONS` donne le chemin du dossier `Interface/AddOns`. L’ancienne version est gardée à côté, et revient si l’installation échoue. L’installateur la compare d’abord à son archive, qu’il faut garder à la racine du dépôt : il refuse un dossier modifié à la main. Il ne touche jamais aux sauvegardes.

**Les images.** `python tools/branding.py` redessine le logo, `python tools/promo/promo.py` l’animation du README, `python tools/promo/promo.py film` la vidéo. Les images de la fiche sont des captures du jeu. Il faut Node, Playwright et les polices de `tools/preview_fonts.sh`.
