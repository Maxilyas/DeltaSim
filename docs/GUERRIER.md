# Le Guerrier

Au niveau 60, DeltaSim simule les combats du Guerrier Fureur, à deux armes ou à une arme à deux mains, du Guerrier Armes, et du [Guerrier Protection](#protection), jugé sur le temps qu’il tient. Du niveau 10 au niveau 59, Armes et Fureur ont [un DPS à leur niveau, en bêta](AVANT-60.md) ; Protection garde ses statistiques.

Toutes les règles viennent de la révision de [WoWSims Forever](https://github.com/wowsims/forever/tree/e8b256906e33bcbfd9bc4af3ee9dc34d1b2371fb/sim/warrior) dont se sert le reste de l’addon. Aucun nombre n’a été ajusté pour rapprocher un résultat.

## Écarts mesurés

Un cas est un personnage complet, sa préparation et son combat. Chaque référence compte 5 000 combats, 4 000 pour la dernière ligne ; DeltaSim en joue 1 000 pour les trois premières, 1 500 pour les autres, 300 pour la dernière. Le hasard seul explique 0,1 à 0,2 % d’écart.

| | Cas | Écart moyen | Pire cas | Écart sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
| Une cible : tenues, durées, avec et sans raid, une pièce changée | 46 | 0,14 % | 0,53 % | 0,9 DPS |
| Durée tirée à ± 5 s | 46 | 0,15 % | 0,53 % | 1,1 DPS |
| Deux à huit cibles | 18 | 0,14 % | 0,39 % | 3,0 DPS |
| Habitudes de jeu, races, consommables | 62 | 0,14 % | 0,49 % | 0,6 DPS |
| Armes, bijoux et ensembles, avec leur combat entier | 28 | 0,15 % | 0,44 % | 0,8 DPS |
| Talents, un par un | 90 | 0,13 % | 0,51 % | 0,6 DPS |
| Chaque pièce qui a un effet, une par une | 234 | 0,13 % | 0,70 % | 1,6 DPS |

Chaque changement qui vaut au moins 5 DPS a le bon signe. À une cible, l’écart moyen est de 0,12 % à deux armes, 0,17 % à deux mains, 0,12 % pour Armes. Le pire cas est un combat de 45 secondes à deux mains, en raid.

**Les caractéristiques** des 290 personnages de référence sont justes au dernier chiffre, treize nombres chacun.

**Par technique**, écart moyen sur les 46 cas à une cible :

| Technique | Deux armes | Deux mains | Armes |
| --- | ---: | ---: | ---: |
| Main droite | +0,02 % | -0,14 % | -0,14 % |
| Main gauche | +0,07 % | — | — |
| Totem Furie-des-vents | -0,34 % | +0,22 % | +0,04 % |
| Sanguinaire | -0,46 % | +0,57 % | — |
| Frappe mortelle | — | — | +0,02 % |
| Tourbillon | -0,01 % | +0,07 % | — |
| Exécution | -0,14 % | +0,01 % | -1,10 % |
| Frappe héroïque | +0,21 % | +0,15 % | +0,92 % |
| Fulgurance | +0,02 % | -0,56 % | +0,26 % |
| Blessures profondes | +0,20 % | +0,17 % | +0,13 % |
| Pourfendre | +0,13 % | -0,33 % | -0,08 % |
| Heurtoir | — | — | -0,27 % |
| Frappe perforante | -0,32 % | — | -0,84 % |
| Brise-genou | -0,82 % | -0,33 % | -0,35 % |
| Maître d’armes, épées | — | — | -1,33 % |

## Ce qui est simulé

**La rage.** Un coup blanc qui touche en donne 3,46 par seconde de vitesse d’arme, 4,5 avec une arme à deux mains, le double sur un critique, la moitié en main gauche. Les coups du Totem Furie-des-vents et les coups supplémentaires comptent comme des coups de la main droite. Frappe héroïque et Enchaînement remplacent le coup et n’en donnent pas. Une technique ratée ou esquivée rend 80 % de son coût, sauf Exécution, Enchaînement et Tourbillon.

**Les postures.** Changer garde 10 points de rage, 5 de plus par rang de Maîtrise tactique améliorée, et la suivante attend une seconde. Fureur passe en posture de combat pour Fulgurance, Pourfendre et Frappe perforante, puis revient.

**Les techniques.**

| | Rage | Recharge | Dégâts avant l’armure |
| --- | ---: | ---: | --- |
| Sanguinaire | 30 | 6 s | 48 et 45 % de la puissance d’attaque |
| Frappe mortelle | 30 | 6 s | 150 % de l’arme et de 160 |
| Tourbillon | 25 | 10 s | l’arme sur quatre cibles, la main gauche aussi ; 15 ou 30 % de plus sur la première avec le talent |
| Frappe héroïque | 15 | coup suivant | l’arme et 138, ou 157 au rang 9 |
| Enchaînement | 20 | coup suivant | l’arme et 50, deux cibles |
| Exécution | 15 | | 600 et 15 par point de rage qui reste, sous 20 % de vie |
| Fulgurance | 5 | 5 s | l’arme et 35, dans les cinq secondes qui suivent une esquive |
| Heurtoir | 15 | 15 s | l’arme et 87, après 1,5 s d’incantation |
| Frappe perforante | 0 | 15 s | 75 % de l’arme, et 15 points de rage |
| Pourfendre | 10 | | sept fois 21 et 2 % de la puissance d’attaque |
| Brise-genou | 10 | | 45 |
| Fracasser armure | 15 | | 450 points d’armure en moins, cinq fois |

S’y ajoutent Souhait mortel, Témérité, Rage berserker, Rage sanguinaire, Cri de guerre, Attaques circulaires, Reckless Swings et les capacités de race.

**Les talents.** Tous ceux qui changent les dégâts ou la rage. Chacun a été retiré ou ajouté seul, dans les trois spécialisations.

**Les pièces.** Les effets des armes, des bijoux et des ensembles, chacun joué seul contre la référence (`tests/warrior_wear_refs.json`). Ils viennent de la table commune, relue depuis pour le Voleur, le Chasseur et le Paladin aussi : `tools/warrior_effects.py` n’y change plus que trois pièces.

**La rotation.** Les trois listes de priorités de la référence, compilées par `tools/warrior_rotation.py`. La liste suit les talents et l’arme : passer à une arme à deux mains se juge avec la liste qui lui va. Chaque interrupteur de ces listes est une habitude de la salle Adversaire, montrée seulement quand elle change quelque chose dans ce combat :

- Fulgurance, Pourfendre et Brise-genou pour Fureur, le changement de posture et Brise-genou pour Armes ;
- Témérité, que la référence laisse de côté : elle couvre les quinze dernières secondes ;
- Fracasser armure : le poser, l’entretenir, ou le laisser à un autre ;
- les rangs appris dans les livres, Cri de guerre 7 et Frappe héroïque 9.

## Les règles qui ont compté

Chacune a été lue dans le code de la référence après un écart. À regarder en premier si un nombre surprend en jeu.

- L’amélioration que donne une arme commence 10 ms après le coup. La frappe de Furie-des-vents du même instant n’en profite pas.
- Une épée de Maître d’armes tire une fois par Enchaînement, une fois au plus par Tourbillon, jamais sur les frappes d’Attaques circulaires.
- Exécution porte d’abord un coup sans dégâts qui touche toujours, puis le vrai. La rage qui reste n’est dépensée que s’il touche.
- Sans Sanguinaire ou Frappe mortelle dans les talents, la liste ne les attend plus avant une technique plus faible (Fureur sans Sanguinaire : -8,1 % avant cette règle).
- La blessure ouverte par une arme compte comme une technique de la main droite. Cruauté l’aide, et après un coup blanc de cette main elle relance une fois les effets de l’arme. Six armes en ouvrent de plus profondes sous 25 % de vie.
- Un saignement ou un poison peut rater, et chaque nouvelle application remet ses battements à zéro. Deux saignements perdent un dixième de l’armure, trois autres l’armure entière.
- Un sort d’objet rate selon les niveaux seuls. La compétence de l’arme n’y change rien.
- Les huiles d’ombre et de givre gagnent des dégâts à chaque niveau depuis le premier.
- Don d’Arthas ajoute ses 8 dégâts après les multiplicateurs, avant l’armure.
- La frappe recopiée par Attaques circulaires [perd 8,4 %](CLASSES.md#ce-qui-est-fait-dun-coup) contre un boss.
- La marque de Blackhand’s Breadth n’est que sur la première cible : les autres coups d’Enchaînement, de Tourbillon et d’Attaques circulaires n’en profitent pas (`rare.mark`).
- Rien n’est lancé pendant la course du début, ni pendant l’incantation de Heurtoir.
- Un lancer relance les coups d’arme (`sim/core/attack.go`, EV-0334) : l’Huile d’immolation, le lasso d’Infernal Lasso, et Heurtoir sans son talent. La main droite repart de zéro, la gauche de la moitié. La liste ne boit l’huile que quand rien d’autre ne part, deux à sept fois en trois minutes. En raid, avec la meilleure tenue, elle coûte 13 DPS à deux armes, 24 à deux mains, 22 pour Armes. Jusqu’à la 0.32, elle en rapportait 17.

## Limites

- **Armes et Fureur ne reçoivent aucun coup** en raid. Ni rage des dégâts subis, ni Enrager, Folie sanguinaire et Gore Drinker, qui ne servent que quand on est frappé. Protection, lui, les reçoit.
- **La référence joue ses listes, pas un joueur.** Elle réagit en 150 à 350 ms. Une autre façon de jouer peut faire mieux ou moins bien.
- **Annoncés comme non comptés** : 34 pièces, dont Nightfall, qui sert aux sorts des autres, et Ravager ; le bonus de quatre pièces de Chain of the Scarlet Crusade et de Spirit of Eskhandar ; Bloodvine Garb et Blood Tiger Harness, qui demandent un métier. La réponse reste alors « à vérifier ».
- **Les créatures invoquées** par un bijou restent des estimations communes à toutes les classes. L’infobulle le dit.
- **Une créature, une bombe ou une boisson de bijou** part avec la toute dernière ligne de la liste, quand rien d’autre ne peut partir. Ce qui donne des statistiques part d’abord. Jusqu’à la 0.32, tout partait à l’engagement : en 30 secondes, le Dragonnet d’arcanite passait pour rapporter 43 DPS à un Guerrier Fureur à deux mains, WoWSims en mesure 11.
- **Un seul explosif à la fois**, sans la charge de sapeur.
- **Effets des armes sous le niveau 40 environ.** La référence les connaît sans les jouer. DeltaSim les compte, jusqu’à 3 % de plus.
- **Bijoux à recharge partagée.** La référence suit l’ordre des emplacements, DeltaSim celui qui rapporte le plus (`UseOrder.lua`) : jusqu’à 1 % de plus.
- **Renforts et pauses** n’ont pas de référence, comme pour les autres classes.

## Avant le niveau 60

Sans [la bêta](AVANT-60.md), aucun combat, aucun DPS : la page compare des statistiques ([PROGRESSION.md](PROGRESSION.md#quelles-pièces-proposer)). Les nombres d’ici choisissent seulement quelles pièces sont proposées et dans quel ordre (`basis`, dans `Path.lua`). La bêta remplace ceux qui servent à tuer par ce que disent ses combats.

**Avec la bêta**, chaque technique prend le dernier rang appris (`WarriorRanks.lua`, écrit par `tools/warrior_ranks.py`), et il joue une liste à lui (`tools/below60/warrior.apl.json`), compilée avec les trois autres. Elle vient de 62 tenues de vrais Guerriers qui tuent : pas de danse des postures, Sanguinaire avant Tourbillon, Frappe héroïque dès que possible avant le niveau 40, puis à partir de 45 de rage. Une créature le frappe toutes les deux secondes : la rage de ces coups dépend de ses dégâts avant armure et de son niveau, un dixième de plus en posture berserker. Il n’en vit pas : elle fait 1 à 3 % de son DPS, et l’esquive, l’armure ou la défense n’y changent presque rien. Une créature passe 12 % du combat sous 20 % de vie, et non 20 % : Exécution l’achève plus vite.

**Ses trois voies de talents** finissent sur les talents du raid, dans [un ordre mesuré](PROGRESSION.md#lordre-mesuré). Armes : Fulgurance améliorée avant Maîtrise tactique, et Heurtoir amélioré au niveau 35 au lieu de 39. Fureur, deux armes : Enrager dès le niveau 20, avant Furious Precision, et Exécution améliorée avant les cinq de Spécialisation Ambidextrie. Attaques circulaires et Souhait mortel restent au niveau 30, Frappe mortelle et Sanguinaire au 40.

**Comment ils ont été mesurés.** Un Guerrier seul tue des monstres de son niveau, l’un après l’autre : rage par vitesse d’arme, techniques et talents connus à ce niveau, coups reçus, repas quand la vie manque, marche entre deux monstres. On lui ajoute un peu d’une statistique, et on cherche combien de puissance d’attaque raccourcirait autant le tour complet. Ce petit modèle a servi une fois, il n’est pas dans le dépôt. Les combats de niveau 60 de DeltaSim, à qui la même question a été posée, donnent 2 pour la Force, 1,3 à 1,5 pour l’Agilité, 25 à 29 pour 1 % de critique, 14 pour un dégât par seconde d’Armes.

En puissance d’attaque, Armes et Fureur à deux armes ensemble :

| Un point de | 10 | 20 | 30 | 40 | 50 | 59 | Retenu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Force | 2,1 à 2,2 | 2,0 | 2,0 | 2,0 | 2,0 | 2,0 | 2 |
| Agilité | 0,5 | 0,9 à 1,0 | 1,1 à 1,4 | 1,1 à 1,3 | 1,4 à 1,6 | 1,5 à 1,7 | 1,2 |
| Endurance | 0 | 1,1 | 1,0 à 1,3 | 0 à 0,8 | 0,7 à 1,1 | 0,6 à 1,0 | 1 |
| Esprit | 0 | 2,7 à 2,9 | 2,7 à 3,8 | 0 à 2,0 | 1,5 à 2,9 | 1,6 à 2,6 | 0,5 |
| Armure | 0 | 0,05 à 0,06 | 0,06 à 0,07 | 0 à 0,04 | 0,04 à 0,06 | 0,04 à 0,06 | 0,05 |
| 1 % de critique | 3 | 6 | 9 à 11 | 15 à 16 | 19 à 21 | 22 à 25 | 3 à 26 |
| 1 dégât/s, deux mains, Armes | 12,6 | 12,4 | 12,9 | 13,5 | 13,6 | 13,6 | 14 |
| 1 dégât/s, deux mains, Fureur | 13,4 | 13,0 | 14,1 | 10,3 | 9,9 | 9,8 | 10 |
| 1 dégât/s, main droite, Fureur | 9,2 | 9,5 | 9,8 | 6,5 | 6,3 | 6,3 | 10 |
| 1 dégât/s, main gauche, Fureur | 4,3 | 3,9 | 4,4 | 4,1 | 4,0 | 3,9 | 4 |

- **L’Endurance, l’Esprit et l’armure valent zéro** quand le Guerrier n’a pas besoin de manger : au niveau 10, et pour Armes au niveau 40, qui vient d’apprendre Frappe mortelle. Partout ailleurs ils raccourcissent la pause entre deux combats. L’Esprit et l’armure sont écrits en gris : ils départagent des pièces proches, sans passer devant ce que la page compte. L’Esprit est retenu plus bas que mesuré pour cela. L’armure devient une vraie différence à partir d’un vingtième de celle qui est portée : des plaques contre des mailles.
- **L’arme pèse moins pour Fureur** : ses coups partagent la rage entre deux mains, et Sanguinaire, au niveau 40, ne frappe qu’avec la puissance d’attaque. Un seul nombre sert à l’arme à deux mains et à la main droite de deux armes, au milieu de ce qui a été mesuré.
- **La vitesse d’une arme à deux mains** compte pour Armes seulement, dont les techniques frappent avec l’arme. À dégâts par seconde égaux, au niveau 60 : 12 % de moins à 2,0, 10 à 2,5, 6 à 2,9, 2,4 à 3,2, rien au-dessus de 3,4. Rien pour Fureur. Cela règle l’ordre à partir du niveau 20, quand Heurtoir s’apprend ; la page montre la vitesse en gris.
- **L’effet d’une arme.** Pour 188 armes, toutes classes ensemble, la référence donne les dégâts de l’effet. `tools/gear.py` en fait des dégâts par seconde (`proc`, `Gear.lua`), avec sa fréquence, ou une fois par minute quand elle manque : 8 % de ceux de l’arme pour l’effet du milieu, 4 % pour X’caliboar, 13 % pour Pendulum of Doom, 18 % pour Ravager. L’ordre d’une liste en compte la moitié : les techniques, les talents et la Force multiplient les coups de l’arme, pas son effet. Un dégât par seconde d’effet a valu 0,8 dégât par seconde d’arme au niveau 20, 0,6 à 30, 0,5 à 40, 0,4 à 59. L’étourdissement, la hâte ou la Force d’un effet ne comptent pas. La page dit ce que vaut un effet connu, sans jamais l’ajouter aux chiffres. Une arme qui frappe un cinquième plus fort est mieux, quel que soit l’effet de l’ancienne.

**Protection**, en Endurance. Ce qui sert à tenir vient du calcul de [la survie avant le niveau 60](AVANT-60.md#les-trois-tanks) : des tenues de tous les niveaux, un peu plus de chaque statistique, et le milieu de ce qu’on lit. Les mêmes nombres servent au Paladin Protection.

| Un point de | 10 à 19 | 20 | 30 | 40 | 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Armure | 0,014 | 0,026 | 0,031 | 0,033 | 0,032 |
| Défense | 0,06 | 0,19 | 0,30 | 0,42 | 0,55 |
| Score d’esquive | 0,03 | 0,09 | 0,14 | 0,20 | 0,26 |
| Score de parade | 0,02 | 0,07 | 0,11 | 0,155 | 0,21 |
| Score de blocage | 0,02 | 0,065 | 0,12 | 0,12 | 0,13 |
| Valeur de blocage | 0,2 | 0,65 | 1 | 0,65 | 0,65 |
| Vie rendue en 5 s | 0,35 | 0,55 | 0,63 | 0,41 | 0,41 |

Un point d’Endurance vaut 1,0 % de la vie d’un tank habillé pour son niveau à 30, 0,36 % à 59, quand un point de défense évite toujours les mêmes coups : aucun nombre unique ne va. La Force garde 0,5 et l’arme 1,7 : entre deux donjons, le tank tue seul avec elles. Au niveau 60, où ses combats répondent, les poids d’avant restent (défense 0,5, armure 0,05, esquive 0,3).

**Ce que chaque main tient.** Armes prend une arme à deux mains, et rien dans la main gauche. Fureur prend deux armes dès qu’il sait les manier, ou une à deux mains. Protection prend un bouclier. S’il porte une arme à deux mains, la page lui propose quand même des armes à une main et des boucliers, et dit pourquoi.

**Quand.** Les armes de la quête du Tourbillon s’annoncent au niveau 30, où elle est donnée, les deux boucliers des quêtes d’armure au niveau 20, Fury Visor et Razorsteel Shoulders au niveau 50. Une plaque ne s’annonce jamais avant le niveau 40, une arme d’hast jamais avant 20.

`tests/experts/WARRIOR.json` garde 46 choix attendus pour des personnages précis ([ce que c’est](PROGRESSION.md#quelles-pièces-proposer)).

## Protection

Au niveau 60, il se bat contre le boss des pages de WoWSims, qui le frappe toutes les trois secondes : [les coups du boss](CLASSES.md#les-coups-du-boss) disent comment, et ce que vaut un combat. Il lit de combien il tiendrait plus longtemps sans soins, « +4,1 % survie », et avec Maj ce que la pièce change à sa menace et à son DPS. **Ton but**, dans les Réglages, dit laquelle des trois mesures juge une pièce.

Avant le niveau 60, il lit [sa survie](AVANT-60.md#les-trois-tanks), ou [ses dégâts](AVANT-60.md#les-dégâts-dun-tank) contre deux élites d’un donjon s’il choisit ce but.

**Ses écarts contre WoWSims**, en moyenne et au pire (`tests/tank_check.py`). DeltaSim joue 3 000 combats par cas, 1 500 d’une durée tirée, 1 000 pour un talent ou une habitude, 300 pour une pièce.

| | Cas | Ce qu’il encaisse | Menace | Dégâts |
| --- | ---: | ---: | ---: | ---: |
| Les deux bâtis de la page, seul, en raid, préparé, de 45 s à 5 min | 26 | 0,13 %, 0,40 % | 0,13 %, 0,36 % | 0,17 %, 0,52 % |
| Les mêmes, durée tirée | 26 | 0,12 %, 0,38 % | 0,21 %, 0,59 % | 0,27 %, 0,63 % |
| Deux, trois et quatre cibles | 6 | 0,09 %, 0,14 % | 0,08 %, 0,14 % | 0,06 %, 0,09 % |
| Un talent, une habitude ou un peuple à la fois | 70 | 0,08 %, 0,52 % | 0,30 %, 0,66 % | 0,33 %, 0,65 % |
| Une pièce, un enchantement ou les pièces d’un ensemble à la fois | 203 | 0,20 %, 0,62 % | 0,25 %, 0,67 % | 0,26 %, 0,67 % |

Ce qu’un changement apporte s’écarte en moyenne de 0,12 point pour la tenue et de 0,09 point pour le reste. Aucun changement de plus de 0,75 % n’a le mauvais signe.

**Sa rotation** est la liste de la page de la référence (`default.apl`) : Maîtrise du blocage dès qu’elle sert une Vengeance ou que la rage déborde, Vengeance, Heurt de bouclier, Coup de tonnerre, Fracasser armure, Cri démoralisant, Pourfendre, Frappe héroïque, Enchaînement contre plusieurs.

| | Rage | Recharge | Dégâts avant l’armure | Menace en plus |
| --- | ---: | ---: | --- | ---: |
| Heurt de bouclier | 20 | 6 s | 640 à 670 et deux fois la valeur de blocage | 254 |
| Vengeance | 5 | 5 s | 109 à 133 et 25 % de la puissance d’attaque, après une esquive, une parade ou un blocage | 1,25 fois ses dégâts |
| Coup de tonnerre | 20 | 6 s | 103 et 7 % de la puissance d’attaque, quatre cibles, 20 % moins vite | |
| Cri démoralisant | 10 | | 205 de puissance d’attaque en moins | 47 par cible |
| Maîtrise du blocage | 10 | 5 s | 75 % de blocage en plus, deux coups ou 7 s | |
| Frappe héroïque | 15 | coup suivant | l’arme et 138, ou 157 au rang 9 | 145, ou 150 |
| Fracasser armure | 15 | | | 206 et 5 % de la puissance d’attaque |

Posture défensive : un dixième de moins sur tout ce qu’il donne et reçoit, la menace fois 1,8, encore 1,2 avec Défi et un bouclier. Un point de rage que lui rend une technique, un talent ou son bouclier vaut cinq de menace ; celle des coups, donnés ou reçus, aucune.

**Ses habitudes**, dans la salle Adversaire : laisser à un autre Coup de tonnerre, Cri démoralisant, Pourfendre ou Fracasser armure. Personne ne les pose alors dans ses combats : sans les deux premières, il encaisse davantage.

**Sa préparation** est celle de sa page : ses potions, son repas et son élixir d’armure, sans charge de sapeur.

**Sans Heurt de bouclier**, la liste de la référence se perd : elle demande combien de temps il reste à cette technique avant de Fracasser ou de Pourfendre, la question disparaît avec le talent, et elle n’appuie plus jamais sur les deux. Ici, il continue. Avec la même réponse à cette seule question, les trois mesures sont à moins de 0,14 %.

**Ses ensembles.** The Darksoul (+20 de défense à 3 pièces) vaut 3,6 % de survie, Krol’dok 1,8 % à 3 pièces, Imperial Plate, Deathbone et Battleplate of Glory de 0,6 à 1,4 %. Conqueror’s à 5 pièces ajoute la moitié des dégâts et du ralentissement de Coup de tonnerre, Dreadnaught à 2 pièces 75 dégâts à Vengeance. Sont dits et non comptés : Krol’dok à 4 et 5 pièces, Battleplate of Glory à 5, Dreadnaught à 8, l’Écarlate à 4 et 6, Eskhandar à 4. Menace sur les gants et Subtilité sur la cape comptent, 2 % de plus et de moins. Les flammes de Blackblade of Shahram ne menacent personne, comme dans la référence.

**Ce qui n’est pas joué**, en plus de [ce qui ne l’est pour aucun tank](CLASSES.md#les-coups-du-boss) : la potion de pierre et les repas qui rendent de la vie. La référence garde Dernier rempart, Mur protecteur et les capacités raciales de l’Orc et du Nain pour quand sa vie tombe bas : cela ne dépend que de son soigneur, et le banc ne les lance jamais.

## À mesurer en jeu

- L’identifiant des sorts d’Exécution et du Tourbillon de la main gauche dans le compteur de dégâts du client. « Mes vrais combats » les range sous ces deux techniques.
- Les noms français des techniques nouvelles, Frappe perforante et Reckless Swings. Le nom du client passe avant celui de l’addon.
- Ce que la référence marque elle-même comme non vérifié : les frappes d’Attaques circulaires en main gauche et le critique de celles qui viennent d’Exécution.
- Un combat réel de trois minutes dans « Mes vrais combats », pour chaque spécialisation.

## Les fichiers

| | |
| --- | --- |
| `Warrior.lua` | Poids, modèles, pièces, ensembles et consommables. Généré par `tools/gear_modules.py` avec `tools/warrior_effects.py` et `tests/warrior_sets.json` |
| `WarriorProfiles.lua` | Ses caractéristiques, ses habitudes et ce qui n’est pas compté. `ManaProfiles.lua` additionne les pièces avant lui |
| `WarriorRanks.lua` | Ses rangs avant le niveau 60, générés par `tools/warrior_ranks.py` |
| `WarriorRotation.lua` | Les quatre listes, générées par `tools/warrior_rotation.py` |
| `WarriorCombat.lua` | Le combat. Les tables d’attaque viennent d’`Engine.lua`, les bijoux et les races d’`Extras.lua` |
| `WarriorTank.lua` | Ce que Protection y ajoute : sa posture, ses techniques, sa liste, sa menace |
| `Foe.lua`, `FoePieces.lua` | [Les coups du boss](CLASSES.md#les-coups-du-boss), et ce que les pièces font pour qui les reçoit. Communs aux trois tanks |

## Refaire les mesures

```sh
python tests/warrior.py                        # chaque règle contre son nombre, et les 290 personnages
python tests/warrior_check.py --strict         # habitudes, ensembles, talents, puis chaque pièce
python tests/warrior_check.py refs 5000 --only=arms --case="bis raid 45" --detail
python tests/combat_check.py                   # une cible, toutes les classes sauf le Voleur
python tests/low_warrior.py                    # avant le niveau 60, contre WoWSims
python tests/low_tank_dps.py                   # les dégâts de Protection avant le niveau 60, avec ceux du Paladin et de l’Ours
python tests/tank.py                           # Protection : chaque règle contre son nombre, chaque pièce, ses pages
python tests/tank_check.py WARRIOR refs 2000   # ses trois mesures contre WoWSims ; varied, multi, ways, wear
```

Les références se refont dans `.ref/forever` avec `warrior_bench` ; `tools/setup_reference.sh` donne les réglages. `RS_TRACE=1 RS_ONLY=arms RS_CASE="pre raid 180" warrior_bench Execute` écrit un combat ligne par ligne, et `RS_WEAR=12:21670` essaie une pièce. Pour Protection, `tank_bench warrior` et `python tools/tank_wear.py WARRIOR`.

## Ce qui reste

- Les mesures en jeu ci-dessus.
- La menace de Protection avant le niveau 60.
- Des rapports de Guerriers Armes entre les niveaux 24 et 50, et de n’importe quel Guerrier aux niveaux 58 et 59 : aucun n’a été lu.
