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
| Tenues | Comparer des tenues entières en solo, en donjon et en raid, avec ce que rapporte chaque pièce. Lire [celle d’un autre joueur](#la-tenue-dun-autre-joueur). Chercher [la meilleure](OBJECTIFS.md#la-tenue-idéale). Importer et exporter |

Une salle ne s’affiche que si elle a un sens : pas de préparation en mode EP, pas d’adversaire avant le niveau 60.

## D’où viennent les nombres d’une liste

`Bench.lua` mesure des variantes de la fiche pendant les images libres. Une ligne est une fonction `apply(fiche, combat)`, comparée à la même fiche sans elle. Une ligne peut avoir sa propre référence avec `base`.

1. Les lignes visibles d’abord, sur une première série courte, en gris.
2. Puis les mieux placées sur davantage de combats. Le nombre prend alors sa couleur.
3. La ligne sous la souris passe en premier.
4. Une ligne choisie par le joueur (`wanted`) va jusqu’à 200 combats, comme un nombre définitif.

La même ligne, le total de la barre et la comparaison d’un sac donnent le même nombre, parce qu’ils rejouent les mêmes combats. `tests/workshop.py` le vérifie. Huit listes restent en mémoire : revenir en arrière est immédiat. `B.join` ajoute des lignes à la liste affichée : les pièces d’une tenue que le joueur vient de choisir. Une liste dont les nombres ne dépendent pas de toute la fiche le dit avec `ground` : [la progression](FENETRE.md#ma-progression) ne refait que la marche nouvelle.

Le moteur n’a qu’une source de hasard. Une série n’est donc jamais entamée pendant une autre. Un calcul demandé par le joueur passe devant l’Atelier, qui passe devant les sacs. Une infobulle passe entre deux séries. Si elle se ferme au milieu d’un combat, sa série est perdue. En combat, tout s’arrête.

## Le lieu du combat

Trente-quatre objets valent plus en forêt, dans la neige, en ville ou de nuit. « Lieu » place le combat dans une instance, à l’endroit où se trouve le personnage, ou dans des biomes choisis un par un. Solo, Donjon et Raid n’ont aucun lieu : un bonus n’est jamais compté en silence. Les règles viennent de WoWSims (`tools/areas.py`, `tests/biomes.py`).

## La tenue d’un autre joueur

![Ce que la tenue d’un autre donnerait sur toi](media/tenue-d-un-autre.jpg)

Sous la liste des tenues, une bande dit qui est en cible et ce que l’on peut en faire, avant tout clic. **Lire sa tenue** lit ce qu’il porte, enchantements et suffixes compris (`Inspect.lua`). Sa tenue entre dans la liste, portée par le personnage : mes talents, ma race, ma préparation.

À droite, la même tenue en solo, en donjon et en raid, puis **Pièce par pièce** : ce que chaque changement rapporte seul sur la tenue portée. Un clic sur une ligne essaie ce changement, **Essayer** met toute la tenue, **Garder** l’enregistre. Les deux mains changent ensemble quand l’une ne peut pas suivre seule. Un anneau ou un bijou commun aux deux tenues n’est pas une différence, quel que soit son côté.

| Situation | Ce que dit la bande |
| --- | --- |
| Personne, une créature, soi-même | Cibler un joueur de sa classe |
| Une autre classe | Son nom, sa classe, et que seules les tenues de la même classe se comparent |
| Adversaire, trop loin, refus du jeu, fenêtre du jeu ouverte sur quelqu’un d’autre | La raison, et quoi faire |
| Deux demandes en moins de deux secondes | Attendre |
| Pas de réponse en cinq secondes, joueur parti, aucune pièce donnée | Ce qui s’est passé. Rien n’est redemandé sans un clic |

- **Une pièce inconnue** du catalogue, ou cachée par le client, laisse la mienne à sa place, et le panneau de droite dit combien. Un enchantement illisible ne compte pas, et c’est dit.
- **Les noms ne sont pas enregistrés.** Les six dernières tenues lues restent en mémoire jusqu’à la déconnexion. Seul **Garder** en met une dans la sauvegarde, sous ce nom et telle qu’elle a été lue : un emplacement illisible reste le mien, et la phrase pour la discussion le dit aussi.
- **Un bouton DeltaSim** apparaît à côté de la fenêtre d’inspection du jeu, pour un joueur de la même classe et au niveau 60. Il ouvre cette salle sur sa tenue.
- **Une classe sans moteur** compare ces tenues par points, quand son rôle en a. Sinon la salle et le bouton n’apparaissent pas ([les neuf classes](CLASSES.md)).

### Ce que le client permet

Lu dans le code d’interface de Forever 1.60.1 (71542), sous `Interface/AddOns`. `tests/client_api.py` relit ces points.

| Sujet | Source | Conséquence |
| --- | --- | --- |
| `NotifyInspect` n’est ni protégé ni restreint | `Blizzard_APIDocumentationGenerated/PlayerScriptDocumentation.lua`, ligne 1516 | Un addon peut demander, hors combat |
| La réponse est `INSPECT_READY`, avec l’identifiant du joueur | `PaperDollInfoDocumentation.lua`, ligne 352 | Une réponse pour quelqu’un d’autre est ignorée |
| Le serveur abandonne les demandes trop rapprochées | `Blizzard_InspectUI/Camelot/Blizzard_InspectUI.lua`, ligne 106 | Deux secondes entre deux demandes, jamais de seconde demande automatique |
| Le jeu écrit l’unité au moment de demander, ouvre sa fenêtre à la réponse, oublie le joueur en la fermant | Même fichier, lignes 41 à 50, 88 à 95 et 144 à 152 | Fenêtre ouverte sur le même joueur : ses pièces sont lues sans rien demander. `ClearInspectPlayer` seulement si aucune fenêtre du jeu n’inspecte |
| Le menu du jeu refuse un adversaire, une cible trop loin, et tout le monde quand on est mort | `Blizzard_UnitPopupShared/UnitPopupSharedButtonMixins.lua`, lignes 285 à 302 | `UnitCanAttack`, `UnitIsDeadOrGhost`, `CanInspect` et `CheckInteractDistance` donnent la raison |
| Identité, classe et nom peuvent être cachés | `UnitDocumentation.lua`, lignes 911, 1241, 2489 et 3296 | `issecretvalue` sur chaque réponse. Sans identité, rien n’est lu |
| Les pièces se lisent par lien | `Blizzard_InspectUI/Mainline/InspectPaperDollFrame.lua`, ligne 220 | Le lien porte l’enchantement et le suffixe. Il arrive parfois après la réponse : relu pendant trois secondes au plus |

La fenêtre d’inspection n’est ni modifiée ni accrochée à une fonction. Le bouton est créé hors combat, comme celui de la fenêtre du personnage (`Dock.lua`, `K.face` et `K.foot`).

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
- Les talents de l’autre joueur ne sont pas lus : sa tenue est essayée avec les miens.
- La valeur d’un talent est celle d’un point ajouté ou retiré à cette fiche. Deux valeurs ne s’additionnent pas.
- Aucun essai en jeu pour l’instant.
