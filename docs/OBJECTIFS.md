# Où trouver mieux

La page Objectifs répond à trois questions : où aller, dans quel ordre, et pour gagner quoi. Elle tient compte de ce que le personnage a déjà fait.

![Les lieux, du plus facile au plus dur](media/objectifs.jpg)

## Les pièces retenues

`Goals.lua` parcourt le catalogue de la classe et garde ce que ce personnage peut réellement obtenir.

- Une source connue, de sa faction, dans une phase sortie.
- Pas une quête déjà terminée. Une quête acceptée est signalée.
- Un objet lié à son artisan seulement si le personnage a ce métier.
- Pas de suffixe aléatoire : personne ne sait lequel tombera.

Honneur, réputations et récompenses qui terminent un raid forment un lieu à part, jamais conseillé en premier.

Pour chaque lieu et chaque emplacement, un classement sur le papier retient quelques candidats (`G.tries`). Ce classement ne devient jamais un nombre affiché.

## L’ordre des lieux

L’effort va de 0 à 1 : marchands, quêtes, donjons selon le niveau de leur butin, monstres rares, artisans, puis raids.

Un lieu est **à ta portée** si le personnage y a déjà tué un boss, ou s’il dépasse de peu ce qu’il a fait ou ce qu’il porte. Les victoires viennent des statistiques du jeu et des combats gagnés avec l’addon (`Kills.lua`). Le joueur peut aussi dire si les raids font partie de ses projets.

Le lieu conseillé est le plus facile qui donne au moins trois quarts du meilleur gain à portée. Un personnage qui n’a jamais fait de donjon commence par les quêtes : leur récompense est certaine.

## Les nombres

1. Une série courte, de six à douze combats selon leur durée, trouve la meilleure pièce de chaque lieu ([pourquoi si peu suffit](MOTEUR.md)).
2. Les premières passent à 60 combats, puis à 200 si un doute subsiste. Ces combats sont nouveaux : une pièce choisie parce qu’elle a eu de la chance ne garde pas cette chance dans son nombre.
3. Un lieu montre « … » tant que son nombre peut encore bouger.

**Tout porté.** Les gains de plusieurs pièces ne s’additionnent pas : deux armes veulent la même main, un ensemble se casse. La page simule donc la tenue entière du lieu. À Stratholme, treize pièces dont les gains séparés font 167 DPS en donnent 147 ensemble.

Avant le niveau 60, il n’y a pas de combat : un lieu montre le nombre de pièces supérieures ou de compromis utiles, et le niveau où elles sont à portée.

## La tenue idéale

![La meilleure tenue hors raid](media/tenue-ideale.jpg)

Dans l’Atelier, **Tenues**, puis **La meilleure tenue**, cherche parmi les affaires du joueur, tout ce qui existe hors raid, ou tout ce qui existe. Une case ajoute l’honneur, les réputations et les jetons.

`Ideal.lua` procède ainsi :

1. Pour chaque emplacement, les meilleures pièces mesurées une par une, puis les mieux placées sur le papier, les ensembles complets et les pièces des modèles publiés par WoWSims.
2. Un tour de tous les emplacements. Chaque candidat est essayé à côté du reste de la tenue, les trois meilleurs une seconde fois. Les deux armes sont aussi essayées ensemble, et les pièces d’ensemble échangées par groupes. On recommence dans l’autre sens tant que quelque chose s’améliore.
3. Deux départs éloignés : la meilleure pièce de chaque emplacement, puis le meilleur modèle publié. Partir d’un seul côté laissait parfois la recherche sur une tenue moyenne (674 au lieu de 703 DPS pour le Paladin).
4. Un dernier choix entre les pièces retenues des deux côtés, sur davantage de combats.
5. Le résultat est mesuré sur 200 combats qui n’ont pas servi à le choisir.

Mesuré hors jeu sur trois personnages de niveau 60, combat de 60 secondes, mêmes enchantements pour toutes les tenues. Les tirages différents donnent la même réponse à 1 % près. La recherche demande 15 à 27 secondes de calcul, soit une à deux minutes en jeu à la vitesse normale.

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

`python tests/goals.py` : victoires lues en deux langues, 60 combats derrière chaque lieu, portée, quêtes terminées, interruptions, mémoire, lieu suivi, tenue entière d’un lieu, trois classes de 12 à 45. `python tests/ideal.py` : tenue idéale.

## Limites

- La probabilité de butin et le temps de trajet ne sont pas comptés.
- 3 076 des 4 132 objets du Voleur ont une source dans la base de référence. Les autres n’apparaissent pas sur la carte.
- Le prix d’un artisan n’est pas connu. Ses pièces restent sur la carte sans être le conseil principal.
