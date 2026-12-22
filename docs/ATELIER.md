# L’Atelier

L’Atelier répond à « et si je changeais ceci ? ». Il remplace les neuf onglets du mode Expert depuis la 0.24.0. Rien n’est équipé, acheté ni dépensé en jeu : tout se passe sur un personnage d’essai.

![Une pièce, un emplacement, tout ce qui peut la remplacer](media/atelier-pieces.jpg)

## Le personnage d’essai

La fiche (`S.sheet`) porte l’équipement, les enchantements, les talents et la préparation. Le vrai personnage (`W.real()`) est l’équipement porté avec les talents appris, sous la même préparation et le même combat.

- Chaque changement relance le total. La barre du bas montre ce total et l’écart avec la vraie tenue, avec les mêmes combats pour les deux.
- « Tes essais » liste ce qui diffère, avec une croix pour revenir sur un seul changement. **Annuler** défait le dernier, jusqu’à vingt.
- « Remettre ma vraie tenue » reprend l’équipement et les talents du personnage.

## Cinq salles

![Ce que chaque point de talent rapporte](media/atelier-talents.jpg)

![Ce que le groupe et les sacs apportent](media/atelier-preparation.jpg)

| Salle | Contenu |
| --- | --- |
| Pièces | Un emplacement, ce qu’il porte, et tout le catalogue de la classe. Objet, enchantement, suffixe, poison et pierre. Filtres : tout, hors raid, mes affaires, suivies. « Tout le personnage » compare les enchantements de tous les emplacements, par gain ou par pièce d’or |
| Talents | Les trois arbres. Chaque talent montre ce qu’il rapporte ou ce que coûterait son retrait. Spécialisations connues, races, code WoWSims |
| Préparation | Améliorations du groupe, consommables, affaiblissements de l’ennemi, poisons et pierres, chacun avec sa valeur |
| Adversaire | Six combats de départ, durée, niveau, armure, type, nombre de cibles, pause, lieu. Chaque choix de la rotation montre ce qu’il change |
| Tenues | Comparer des tenues entières en solo, en donjon et en raid. Chercher [la meilleure](OBJECTIFS.md#la-tenue-idéale). Importer et exporter |

Une salle ne s’affiche que si elle a un sens : pas de préparation en mode EP, pas d’adversaire avant le niveau 60.

## D’où viennent les nombres d’une liste

`Bench.lua` mesure des variantes de la fiche pendant les images libres. Une ligne est une fonction `apply(fiche, combat)`, comparée à la même fiche sans elle. Une ligne peut avoir sa propre référence avec `base`.

1. Les lignes visibles d’abord, sur une première série courte, en gris.
2. Puis les mieux placées sur davantage de combats. Le nombre prend alors sa couleur.
3. La ligne sous la souris passe en premier.

La même ligne, le total de la barre et la comparaison d’un sac donnent le même nombre, parce qu’ils rejouent les mêmes combats. `tests/workshop.py` le vérifie. Huit listes restent en mémoire : revenir en arrière est immédiat.

Le moteur n’a qu’une source de hasard. Une série n’est donc jamais entamée pendant une autre. Un calcul demandé par le joueur passe devant l’Atelier, qui passe devant les sacs. Une infobulle passe entre deux séries. En combat, tout s’arrête.

## Le lieu du combat

Trente-quatre objets valent plus en forêt, dans la neige, en ville ou de nuit. « Lieu » place le combat dans une instance, à l’endroit où se trouve le personnage, ou dans des biomes choisis un par un. Solo, Donjon et Raid n’ont aucun lieu : un bonus n’est jamais compté en silence. Les règles viennent de WoWSims (`tools/areas.py`, `tests/biomes.py`).

## Échanger une tenue

`Exchange.lua` lit et écrit le format des addons d’export de WoWSims : un texte JSON avec la classe, la race, le niveau, les talents et les pièces. La race d’un texte importé n’est pas appliquée. Une pièce inconnue est comptée et signalée. La ligne pour Pawn reprend les poids mesurés par la page Combat, pour cette tenue et ce combat.

## Ajouter une salle

```lua
local R={needs="fights"}          -- "fights", "sixty", "simulation" ou rien
DeltaSim.workshop.rooms.name=R    -- et son nom dans W.order
function R.draw(ui,X,Y,w,h) … end -- enter() et leave() sont facultatifs
```

Afficher une liste mesurée : `B.show(id, lignes)` une fois par état, `B.look(lignes visibles)` à chaque dessin, `W.window` et `W.value` pour la présentation. Changer la fiche passe toujours par `W.change(fonction)`, le combat par `W.fight(fonction)` : l’annulation et le total suivent.

## Limites

- Les prix demandent Auctionator, et les composants viennent du client. Sans l’un des deux, aucun prix n’est affiché.
- La valeur d’un talent est celle d’un point ajouté ou retiré à cette fiche. Deux valeurs ne s’additionnent pas.
- Aucun essai en jeu pour l’instant.
