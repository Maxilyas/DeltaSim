# Où trouver mieux

La page Objectifs répond à trois questions : où aller, dans quel ordre, et pour gagner quoi. Elle tient compte de ce que le personnage a déjà fait.

![Les lieux, du plus facile au plus dur](media/objectifs.jpg)

## Les pièces retenues

`Goals.lua` parcourt le catalogue de la classe et garde ce que ce personnage peut réellement obtenir.

- Une source connue, de sa faction, dans une phase sortie. Le camp d’une pièce se lit dans ses vendeurs et ses quêtes, puis dans le grade écrit dans son nom (`side`, dans `tools/gear.py`).
- Pas une quête déjà terminée. Une quête acceptée est signalée.
- Un objet lié à son artisan seulement si le personnage a ce métier.
- Pas de suffixe aléatoire : personne ne sait lequel tombera.
- Une limite par famille de pièces d’artisan. La base en compte deux, le client une seule avant un déblocage : son nombre passe devant (`M.limit`).

Honneur, réputations et récompenses qui terminent un raid forment un lieu à part, jamais conseillé en premier.

Pour chaque lieu et chaque emplacement, un classement sur le papier retient quelques candidats (`G.tries`). Ce classement ne devient jamais un nombre affiché. Chaque candidat reçoit ensuite une estimation.

**Le papier ne suffit pas au niveau 60.** Il connaît la classe, pas ce personnage, et il donne une prime aux pièces de l’ensemble porté. Jusqu’à la 0.47, un Druide Ours en ensemble de donjon lisait « Rien de mieux à trouver » là où l’Atelier montrait +2 % de survie. Dès que les combats ont dit ce que vaut un point de chaque statistique pour ce personnage, chaque lieu est donc relu avec ces valeurs, et ses meilleures pièces rejoignent la recherche (`widen`, `G.again`). Les armes et les pièces qui n’ont qu’un effet gardent l’ordre du papier.

Mesuré sur vingt façons de jouer, une tenue chacune, contre toutes les pièces du jeu : 42 emplacements sur 280 où il manquait plus de 0,3 % avant, 6 après. « Rien de mieux » à tort : 14 avant, aucun après. La recherche joue 1 à 9 % de combats de plus, et lit jusqu’à un tiers de pièces en plus (cinq personnages).

## L’ordre des lieux

L’effort va de 0 à 1 : marchands, quêtes, hôtel des ventes, quêtes à plusieurs, donjons selon le niveau de leur butin, monstres rares, artisans, puis raids.

**Une quête n’est pas toujours une course en solo.** La base de référence ne dit pas lesquelles demandent un groupe, le client du jeu si (`N.task`, `Names.lua`) : son type, la taille du groupe et son niveau, dès que ses données sont chargées. Une quête de groupe ou de donjon passe alors dans « Quêtes à plusieurs », une quête de raid attend avec l’honneur. Seules les quêtes affichées sont demandées au serveur, une fois chacune. Les réponses déplacent les pièces, et la suite de la liste est demandée à son tour. Le client garde ces données d’une session à l’autre. « Faisable en solo » n’est écrit que si le client l’a confirmé pour toutes les pièces de la page.

Au niveau 60, l’hôtel des ventes n’existe qu’avec Auctionator (`I.price`, `Insights.lua`) : une pièce qui se lie quand elle est équipée, un prix vu depuis sept jours au plus, et pas plus d’or que le personnage n’en a. Il n’est jamais le conseil « Commence ici » : une pièce vue hier peut être vendue aujourd’hui. Avant le niveau 60, il montre aussi [les pièces vertes](PROGRESSION.md#quelles-pièces-proposer) dont le suffixe sert le rôle, sans prix.

Un lieu est **à ta portée** si le personnage y a déjà tué un boss, ou s’il dépasse de peu ce qu’il a fait ou ce qu’il porte. Les victoires viennent des statistiques du jeu et des combats gagnés avec l’addon (`Kills.lua`). Le joueur peut aussi dire si les raids font partie de ses projets.

Le lieu conseillé est le plus facile qui donne au moins trois quarts du meilleur gain à portée. Un personnage qui n’a jamais fait de donjon commence par les quêtes : leur récompense est certaine.

## Les nombres

1. Quelques combats mesurent ce que vaut chaque statistique et chaque effet pour cette fiche. Toutes les pièces ont alors une estimation d’un coup, écrite en gris avec « ≈ » ([comment, et ce que cela perd](MOTEUR.md#lestimation)).
2. La carte est dessinée une fois, à partir de ces estimations. Jusqu’à la recherche suivante, ses lieux gardent leur place : seuls leurs nombres changent.
3. Les combats vont à ce que l’estimation laisse ouvert : les pièces assez proches de la première d’un lieu pour la dépasser. Les autres sont écartées sans combat. Une bague et un bijou sont essayés dans leurs deux emplacements.
4. La première de chaque lieu reçoit son nombre : 24 combats si l’écart dépasse largement sa marge, sinon 60, puis 200. Ces combats sont nouveaux : une pièce choisie parce qu’elle a eu de la chance ne garde pas cette chance dans son nombre.
5. **La pièce qu’il regarde** sur la page d’un emplacement va plus loin que ce que le choix demande : 200 combats, puis 600, jusqu’à ce que sa marge soit un cinquième de l’écart (`G.study`). Un totem affichait +7,2 à 5,9 près après 60 combats, pour un vrai gain de 3. Une pièce de ses sacs reçoit les siens par les infobulles.
6. Le lieu conseillé d’abord, avec toutes ses pièces, puis le reste de la carte. Les lieux absents de la carte viennent en dernier, sans faire attendre la page. Ouvrir un lieu ou un emplacement le fait passer devant.

**Fenêtre fermée.** La même recherche travaille hors combat, après l’équipement porté et les sacs, à 2 ms par image. La fenêtre s’ouvre alors sur une carte finie. Le réglage « Chercher où trouver mieux » l’arrête.

**Ce qui est gardé.** Trois combats différents en mémoire, le dernier d’une session à l’autre avec la valeur des statistiques. Une pièce changée fait refaire les estimations. Les nombres des autres emplacements disent seulement par où commencer.

**Tout porté.** Les gains de plusieurs pièces ne s’additionnent pas : deux armes veulent la même main, un ensemble se casse. La page simule donc la tenue entière du lieu. À Stratholme, treize pièces dont les gains séparés font 167 DPS en donnent 147 ensemble.

Avant le niveau 60, il n’y a pas de combat : un lieu montre le nombre de pièces supérieures ou de compromis utiles, et le niveau où elles sont à portée.

## La tenue idéale

![La meilleure tenue hors raid](media/tenue-ideale.jpg)

Dans l’Atelier, **Tenues**, puis **La meilleure tenue**, cherche parmi les affaires du joueur, tout ce qui existe hors raid, ou tout ce qui existe. Une case ajoute l’honneur, les réputations et les jetons. Une pièce qui se lie quand elle est équipée et qui tombe partout dans le monde n’a pas de lieu : elle vient de l’hôtel des ventes, sans prix si Auctionator ne le connaît pas.

`Ideal.lua` procède ainsi :

1. Pour chaque emplacement, les meilleures pièces mesurées une par une, puis les mieux placées sur le papier, les ensembles complets et les pièces des modèles publiés par WoWSims.
2. Un tour de tous les emplacements. Chaque candidat est essayé à côté du reste de la tenue, les trois meilleurs une seconde fois. Les deux armes sont aussi essayées ensemble, et les pièces d’ensemble échangées par groupes. On recommence dans l’autre sens tant que quelque chose s’améliore, avec les six candidats arrivés le plus près. Un combat déjà joué n’est jamais rejoué.
3. Deux départs éloignés : la meilleure pièce de chaque emplacement, puis le meilleur modèle publié. Partir d’un seul côté laissait parfois la recherche sur une tenue moyenne (674 au lieu de 703 DPS pour le Paladin).
4. Un dernier choix entre les pièces retenues des deux côtés, sur davantage de combats.
5. Le résultat est mesuré sur 200 combats qui n’ont pas servi à le choisir.

**Comparée à des tenues que l’addon ne connaît pas.** Le 26 décembre 2026, WoWSims a publié deux nouvelles tenues de raid du Guerrier, plus récentes que la révision épinglée. Mêmes talents, mêmes enchantements, mêmes améliorations, 180 s, 5 000 combats joués par WoWSims : la tenue cherchée par DeltaSim vaut 1 227 DPS contre 1 180 en Armes, et 1 202 contre 1 200 en Fureur à deux armes. L’écart vient surtout d’un bijou donné par une quête, Blackhand’s Breadth. La recherche n’est pas parfaite pour autant : en Fureur, trois pièces changées ensemble auraient encore donné 1,4 %, moins que sa marge.

Mesuré hors jeu avec la 0.24.0, sur trois personnages de niveau 60, combat de 60 secondes, mêmes enchantements pour toutes les tenues. Les tirages différents donnent la même réponse à 1 % près. Depuis que rien n’est rejoué, la recherche demande 9 à 20 secondes de calcul, soit 25 à 55 secondes en jeu à 60 images par seconde (Voleur, Paladin, Guerrier et Mage, quatre tirages chacun).

| Personnage | Tenue portée | Modèle pré-raid de WoWSims | Trouvée hors raid | Avec honneur, réputations et jetons |
| --- | ---: | ---: | ---: | ---: |
| Voleur, Combat | 721 | 1 064 | 1 044 à 1 055 | 1 125 |
| Chasseur, Précision | 598 | 776 | 824 à 825 | 840 |
| Paladin, Vindicte | 522 | 669 | 702 à 704 | 726 |

Les modèles publiés contiennent eux-mêmes des pièces d’honneur et de réputation. Celui du Voleur les dépasse donc quand la recherche s’en prive.

Les talents restent ceux de la fiche. La case « Puis mes talents et mes habitudes » cherche ensuite ceux qui vont le mieux à la tenue trouvée, et compte le tout dans un seul nombre : voir [l’Atelier](ATELIER.md#la-tenue-puis-les-talents-et-les-habitudes).

**En faire mon but** ajoute ses pièces aux favoris et affiche sur la carte combien sont déjà obtenues, avec le gain restant. DeltaSim prévient quand l’une d’elles tombe.

## Suivre un lieu

Le lieu suivi reste affiché sous la mini-carte (`Tracker.lua`) avec les pièces qui manquent. À l’entrée d’une instance, une ligne dans le chat rappelle ce qu’elle peut encore améliorer.

## Vérifications

`python tests/goals.py` : victoires lues en deux langues, des combats nouveaux derrière chaque lieu, portée, quêtes terminées, quêtes à plusieurs, interruptions, travail fenêtre fermée, mémoire, lieu suivi, tenue entière d’un lieu, trois classes de 12 à 45. `python tests/ideal.py` : tenue idéale.

## Limites

- La probabilité de butin et le temps de trajet ne sont pas comptés.
- 3 077 des 4 132 objets du Voleur ont une source dans la base de référence. Les autres n’apparaissent pas sur la carte.
- Le prix d’un artisan n’est pas connu. Ses pièces restent sur la carte sans être le conseil principal.
