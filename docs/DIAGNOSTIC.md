# Le diagnostic

Aucun contrôle du projet ne s’exécute dans le jeu : le client de test est simulé. Quand une page reste vide chez un joueur, rien ne dit pourquoi. `Checkup.lua` le demande au vrai client et l’écrit dans un texte à copier. Les derniers combats du joueur y sont joints : un seul texte, une seule fois, pour qui veut aider.

## Ce que voit le joueur

**Réglages**, puis **Un souci ?**, ou `/dsim diagnostic`. Six lignes disent ce que le jeu donne à DeltaSim : les pièces portées, les talents, les techniques connues, le compteur de dégâts, les coups entendus en combat, les erreurs gardées. Des talents remplacés par un modèle ne passent pas pour lus, et un compteur éteint dit où l’allumer. Dessous, une case, le bouton **Sélectionner** qui en prend tout le texte, puis Ctrl+C : le client ne laisse aucun addon copier à la place du joueur (`CopyToClipboard`, `HasRestrictions`). Il le colle dans une discussion, ou dans une [demande](https://github.com/Maxilyas/DeltaSim/issues). Il n’y a rien à choisir, et rien ne part tout seul.

## Ce que dit le texte

Une seule ligne : une case du jeu perd les fins de ligne. `DeltaSim-diag-1`, puis des parties séparées par `; `, de la forme `nom=valeur`. Une partie vide n’est pas écrite. Après la dernière viennent [ses combats](#ses-derniers-combats).

| Partie | Ce qu’elle dit |
| --- | --- |
| `addon`, `client`, `language` | Les versions, la langue du jeu et celle de DeltaSim |
| `class`, `role` | Classe, niveau, peuple. Rôle, moteur en place, bêta allumée ou non |
| `outfits` | Combien de tenues, et pour chacune : son rôle, qui l’a dit, ses pièces, les emplacements laissés, les pièces illisibles ou perdues, celles de la banque (`b10`). `*` : celle qu’il porte. Jamais son nom |
| `gear`, `talents`, `skills` | Les pièces par emplacement, le code des talents, leurs points, ceux qu’il a payés si le jeu en a donné d’autres (`bought`), ceux qui restent (`free`), la compétence de chaque arme |
| `ranks` | Les rangs de techniques appris, sur ceux de ce niveau que la bêta sait jouer. `missing` : ceux au-dessus du dernier connu. `never` : le premier rang de chaque technique dont le jeu ne connaît aucun, souvent un talent qu’il n’a pas |
| `shots`, `pet` | Les munitions et le carquois d’un Chasseur, le familier ou le démon |
| `auras`, `oils` | Ce qui a été lu des améliorations, des consommables et des armes. `spells` : le numéro de chaque amélioration sur lui, pour expliquer un écart de `sheet` |
| `sheet` | Le personnage que DeltaSim construit, puis celui du jeu : `int:100/100`. Un écart sans amélioration sur lui est un défaut du personnage nu, ou d’une pièce. Avant le niveau 60, c’est toujours le personnage de son niveau, même quand son rôle n’a pas de combat simulé |
| `wear` | Ce que répond le jeu quand on lui demande si son arme peut être portée, puis une pièce de l’armure la plus lourde de sa classe, à son niveau (`heaviest`, dès le niveau 40) |
| `meter`, `fights`, `last` | Le compteur de dégâts (`off` : éteint dans les options du jeu), les combats gardés, ce que le dernier a laissé : `dps`, ou `hps`, la mana de la fin et ce que le compteur donne en trop (`over`) pour un soigneur. `acting 15 s and 30` : le temps où il s’est battu, puis celui de son familier, quand ce n’est pas tout le combat ou qu’il est connu. `carried 2+0+2` : du groupe, de ses sacs, du monde. `off 13165` : ce qu’il met sur lui et qui manquait au début du combat, `nothing` si rien ne manquait. `healed 80 over 0` : les soins que le compteur donne quand le combat d’un soigneur est lu en dégâts, `none` s’il ne le nomme pas. `gap ap:+83 pace:-0.43` : de combien la fiche du jeu, au début du combat, s’écarte de celle du combat rejoué ; `none`, rien. `pace` : les secondes entre deux coups. Un sceau, un cri ou une posture que le joueur se donne y laisse un écart normal : l’écran n’en dit rien |
| `heard` | Combien de fois chaque événement est arrivé, et la forme du premier |
| `absent` | Les fonctions et les événements que ce client n’a pas |
| `dps`, `memory`, `time`, `work` | Le total du moment, [la mémoire](#ce-que-dit-memory), les temps par image que mesure le client, les pièces en attente. `weighed in` : le temps que le client a pris pour peser tous les addons, compté dans la plus longue image du texte suivant |
| `screen`, `font`, `beside` | L’écran, l’échelle, si les lettres sont mesurées, les autres addons qui dessinent sur les mêmes fenêtres |
| `bags` | Au dernier dessin des sacs : les emplacements du jeu + ceux d’un autre addon, puis les signes posés |
| `blocked`, `error …` | Ce que le client a refusé à DeltaSim, et les erreurs gardées |

`absent` : la fonction n’existe pas. `refused` : elle a échoué. `hidden` : le client cache la valeur. `text12` : un texte de douze signes. `list3` : une table de trois éléments.

## Ses derniers combats

`; DeltaSim-carnet-1;…` : les mêmes lignes que [le carnet](CARNET.md#le-texte-copié), à la lettre. Aucun des deux formats n’a changé, et chacun se lit seul (`K.letter`, `Checkup.lua` ; `L.recent`, `Logbook.lua`).

- **Les dix de la liste** de **Mes vrais combats**, sans rien allumer : un ami qui vient d’installer l’addon n’a pas de carnet. Chacun garde sa ligne, et ce que le joueur portait, à côté du reste. Un combat gardé avant la 0.47 n’en a pas.
- **Davantage quand le carnet est allumé** : les plus récents, tant que leurs lignes tiennent dans 8 000 signes (`L.SENT`), quarante à soixante combats. **Copier mes mesures** donne ceux de la dernière session, ou tout le carnet.
- **Aucun combat** : le diagnostic part seul.
- **Jamais** un combat contre un autre joueur, ni un combat de moins de quatre secondes.

**Combien de signes.** Un vrai diagnostic en fait 1 500, dix combats 1 200 à 2 000 dans le client simulé : 3 500 environ, et moins de 10 000 avec un carnet plein. Discord s’arrête à 2 000 signes par message et fait un fichier joint d’un texte plus long. En dessous, il ne reste de place que pour un ou deux combats : mieux vaut un fichier qui en dit assez. Au-delà de 8 000 signes de combats, deux fois plus de combats ne retirent que 30 % à la marge d’une moyenne, et le texte devient lourd partout ailleurs. La case, elle, n’a pas de limite (`SetMaxLetters(0)`) : 20 000 signes du carnet y ont déjà été copiés en jeu.

`python tools/measures.py texte.txt` lit les trois : le diagnostic seul, le carnet seul, les deux ensemble.

## Ce qui n’y est jamais

Un nom, un royaume, une guilde, un identifiant. D’un texte, seule sa longueur est écrite ; d’un familier, sa famille ; d’une créature, son numéro. Une erreur gardée perd le nom du joueur, de son royaume, de sa guilde, de son familier, de sa cible et de son groupe. `tests/checkup.py` donne des noms au client de test et refuse chacun d’eux dans le texte.

## Ce que dit `memory`

Deux choses à la fois : ce que l’addon garde, et ce que ses calculs ont laissé depuis que le client a ramassé la mémoire pour la dernière fois. Le nombre monte donc pendant un calcul et retombe plus tard : ce n’est pas une fuite.

Ce que laisse chaque geste, en Mo, dans le client simulé et sans les combats, dans la 0.39.0 puis depuis. `python tests/memory.py --table` refait ces nombres et donne la part des combats. Sans `--table`, il refuse un retour en arrière :

| | Voleur, niveau 60 | Paladin, niveau 42 |
| --- | ---: | ---: |
| Gardée après la connexion | 15,8 → 12,5 | 16,6 → 15,1 |
| Gardée après tous ces gestes | 25,2 → 16,5 | 25,9 → 24,6 |
| Survoler vingt pièces | 0,2 | 0,3 |
| Une souris posée une minute sur une pièce | 3,4 → 1,2 | 4,0 → 1,1 |
| Ouvrir la fenêtre | 1,4 → 0,4 | 1,4 → 0,3 |
| Tourner les cinq pages | 4,4 → 1,2 | 13,0 → 0,7 |
| Changer une pièce, les recherches comprises | 47 → 23 | 122 → 37 |
| Un DPS complet, les recherches comprises | 47 → 23 | 122 → 37 |

- **Ce qui est gardé** : 4 Mo de code et 6 à 8 de données au chargement, puis les réponses des sacs, des listes et des objectifs, que le joueur retrouve sans attendre. Au niveau 59 les listes sont plus longues : 25 Mo pour un Paladin qui frappe, 28 au plus pour un tank. La langue n’y change rien, vingt combats réels ajoutent 0,02 Mo, et une soirée simulée de quatorze pièces changées cesse de grandir à 20 Mo.
- **Un tank en montre plus sans en garder plus** : la première fois qu’il change [son but](AVANT-60.md#les-dégâts-dun-tank), les recherches repartent et laissent 74 Mo, combats compris. Une fois les deux buts connus, refaire tous ces gestes n’en laisse que 7.
- **Avec de gros addons à côté, le client ramasse rarement**, et tout ce qui est laissé s’additionne. Un Paladin de niveau 43 a lu 134 Mo avec la 0.45.0. Sa soirée, rejouée dans le client simulé, laisse 123 Mo à côté des 24 gardés : ouvrir deux fois la fenêtre et ses cinq pages, 58 ; monter d’un niveau puis la rouvrir, 49 ; huit combats réels, 12. Les objectifs et la liste de l’Atelier n’y sont plus relus quand rien de ce qu’ils disent n’a changé : la même soirée en laisse maintenant 82.
- **Avant le niveau 60, une pièce changée laisse plus** : les objectifs sont cherchés deux fois, tout de suite par les statistiques, puis avec les combats de ce niveau. Une recherche laisse 7 à 13 Mo, préparer les combats de ce niveau 5 à 7.
- **DeltaSim ne demande jamais au client de ramasser.** Pour sa seule mémoire, cela arrête le jeu 30 à 45 ms, deux ou trois images, et le client ramasserait en même temps celle de tous les autres addons.

## Règles

- Le diagnostic ne lance aucun combat simulé : [le moteur n’a qu’une source de hasard](ATELIER.md#doù-viennent-les-nombres-dune-liste), et une recherche peut être en cours.
- Il ne lit rien avant qu’on l’ouvre. Seuls une douzaine d’événements sont comptés depuis la connexion, pour savoir s’ils arrivent.
- `K.names` contient chaque fonction du client que l’addon appelle. `tests/checkup.py` refuse une liste incomplète, et la réécrit avec `--names`.
- Un même texte se relit d’une version à l’autre : changer le sens d’une partie change le nombre de `DeltaSim-diag-1`.
