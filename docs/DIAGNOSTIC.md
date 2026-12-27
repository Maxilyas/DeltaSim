# Le diagnostic

Aucun contrôle du projet ne s’exécute dans le jeu : le client de test est simulé. Quand une page reste vide chez un joueur, rien ne dit pourquoi. `Checkup.lua` le demande au vrai client et l’écrit dans un texte à copier.

## Ce que voit le joueur

**Réglages**, puis **Un souci ?**, ou `/dsim diagnostic`. Six lignes disent ce que le jeu donne à DeltaSim : les pièces portées, les talents, les techniques connues, le compteur de dégâts, les coups entendus en combat, les erreurs gardées. Des talents remplacés par un modèle ne passent pas pour lus, et un compteur éteint dit où l’allumer. Dessous, une case à copier, et l’adresse des [demandes](https://github.com/Maxilyas/DeltaSim/issues). Rien ne part tout seul.

## Ce que dit le texte

Une seule ligne : une case du jeu perd les fins de ligne. `DeltaSim-diag-1`, puis des parties séparées par `; `, de la forme `nom=valeur`. Une partie vide n’est pas écrite.

| Partie | Ce qu’elle dit |
| --- | --- |
| `addon`, `client`, `language` | Les versions, la langue du jeu et celle de DeltaSim |
| `class`, `role` | Classe, niveau, peuple. Rôle, moteur en place, bêta allumée ou non |
| `outfits` | Combien de tenues, et pour chacune : son rôle, qui l’a dit, ses pièces, les emplacements laissés, les pièces illisibles ou perdues, celles de la banque (`b10`). `*` : celle qu’il porte. Jamais son nom |
| `gear`, `talents`, `skills` | Les pièces par emplacement, le code des talents, leurs points, ceux qu’il a payés si le jeu en a donné d’autres (`bought`), ceux qui restent (`free`), la compétence de chaque arme |
| `ranks` | Les rangs de techniques que le jeu dit connus, sur ceux de ce niveau, puis ceux que la bêta ne joue pas |
| `shots`, `pet` | Les munitions et le carquois d’un Chasseur, le familier ou le démon |
| `auras`, `oils` | Ce qui a été lu des améliorations, des consommables et des armes. `spells` : le numéro de chaque amélioration sur lui, pour expliquer un écart de `sheet` |
| `sheet` | Le personnage que DeltaSim construit, puis celui du jeu : `int:100/100`. Un écart sans amélioration sur lui est un défaut du personnage nu, ou d’une pièce |
| `wear` | Ce que répond le jeu quand on lui demande si son arme peut être portée, puis une pièce de l’armure la plus lourde de sa classe, à son niveau (`heaviest`, dès le niveau 40) |
| `meter`, `fights`, `last` | Le compteur de dégâts (`off` : éteint dans les options du jeu), les combats gardés, ce que le dernier a laissé |
| `heard` | Combien de fois chaque événement est arrivé, et la forme du premier |
| `absent` | Les fonctions et les événements que ce client n’a pas |
| `dps`, `memory`, `time`, `work` | Le total du moment, la mémoire, les temps par image que mesure le client, les pièces en attente. `weighed in` : le temps que le client a pris pour peser tous les addons, compté dans la plus longue image du texte suivant |
| `screen`, `font`, `beside` | L’écran, l’échelle, si les lettres sont mesurées, les autres addons qui dessinent sur les mêmes fenêtres |
| `bags` | Au dernier dessin des sacs : les emplacements du jeu + ceux d’un autre addon, puis les signes posés |
| `blocked`, `error …` | Ce que le client a refusé à DeltaSim, et les erreurs gardées |

`absent` : la fonction n’existe pas. `refused` : elle a échoué. `hidden` : le client cache la valeur. `text12` : un texte de douze signes. `list3` : une table de trois éléments.

## Ce qui n’y est jamais

Un nom, un royaume, une guilde, un identifiant. D’un texte, seule sa longueur est écrite ; d’un familier, sa famille. `tests/checkup.py` donne des noms au client de test et refuse chacun d’eux dans le texte.

## Règles

- Le diagnostic ne lance aucun combat simulé : [le moteur n’a qu’une source de hasard](ATELIER.md#doù-viennent-les-nombres-dune-liste), et une recherche peut être en cours.
- Il ne lit rien avant qu’on l’ouvre. Seuls une douzaine d’événements sont comptés depuis la connexion, pour savoir s’ils arrivent.
- `K.names` contient chaque fonction du client que l’addon appelle. `tests/checkup.py` refuse une liste incomplète, et la réécrit avec `--names`.
- Un même texte se relit d’une version à l’autre : changer le sens d’une partie change le nombre de `DeltaSim-diag-1`.
